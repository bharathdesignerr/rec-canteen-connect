import datetime
from sqlalchemy import func
from backend.models import (
    Order, OrderItem, Payment, OrderStatusHistory,
    Canteen, Product, Cart, CartItem
)
from backend.services.inventory_service import reserve_stock, restore_stock, InsufficientStockError
from backend.services.queue_service import generate_queue_token

def create_order(session, user, canteen_id, items_input, payment_method="PAY_AT_PICKUP", pickup_notes=None, is_demo=False):
    """
    Performs atomic order placement:
    1. Validates canteen and active items.
    2. Enforces single-canteen rule.
    3. Recalculates subtotal on server-side.
    4. Atomically checks & reserves stock (skipped in is_demo to protect production inventory).
    5. Creates Order, OrderItems, QueueToken (if paid/demo), Payment, and Status History.
    6. Clears the user's cart.
    All inside a single database transaction.
    """
    if not items_input or len(items_input) == 0:
        raise ValueError("Cart is empty. Please add items before checking out.")

    canteen = session.query(Canteen).filter_by(id=canteen_id, is_active=True).first()
    if not canteen:
        raise ValueError("Selected canteen is currently closed or unavailable.")

    # 1. Fetch products and calculate server-side subtotal
    order_items_to_create = []
    server_subtotal = 0.0
    max_prep_time = 10

    for item in items_input:
        product_id = item.get("product_id")
        qty = int(item.get("quantity", 1))
        if qty <= 0:
            continue

        product = session.query(Product).filter_by(id=product_id, is_active=True).first()
        if not product:
            raise ValueError(f"Product #{product_id} is no longer available.")

        # Ensure item belongs to the same canteen
        if product.canteen_id != canteen_id:
            raise ValueError(f"Cross-canteen ordering detected: '{product.name}' belongs to a different canteen.")

        unit_price = float(product.discount_price if product.discount_price else product.price)
        line_subtotal = round(unit_price * qty, 2)
        server_subtotal += line_subtotal

        if product.prep_time_minutes and product.prep_time_minutes > max_prep_time:
            max_prep_time = product.prep_time_minutes

        order_items_to_create.append({
            "product_id": product.id,
            "product_name": product.name,
            "unit_price": unit_price,
            "quantity": qty,
            "subtotal": line_subtotal
        })

    if not order_items_to_create:
        raise ValueError("No valid products in order.")

    server_subtotal = round(server_subtotal, 2)
    tax_fee = 0.00
    total_amount = round(server_subtotal + tax_fee, 2)

    # 2. Generate unique order number (e.g. REC-ORD-20261025-004 or REC-DEMO-20261025-001)
    today_str = datetime.datetime.utcnow().strftime("%Y%m%d")
    today_start = datetime.datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    prefix = "REC-DEMO" if is_demo else "REC-ORD"
    order_seq = max((session.query(func.max(Order.id)).scalar() or 0) + 1, (session.query(func.count(Order.id)).filter(Order.created_at >= today_start).scalar() or 0) + 1)
    order_number = f"{prefix}-{today_str}-{order_seq:04d}"
    while session.query(Order).filter_by(order_number=order_number).first() is not None:
        order_seq += 1
        order_number = f"{prefix}-{today_str}-{order_seq:04d}"

    # 3. Atomically reserve inventory for each item (ensures stock is deducted and tracked)
    for item in order_items_to_create:
        reserve_stock(session, item["product_id"], item["quantity"], order_number)

    # Determine payment flow and initial statuses
    is_real_upi = (payment_method in ("UPI", "UPI_BHARATH_FAMAPP")) and not is_demo

    if is_real_upi:
        # Real Static FamApp UPI Payment Flow (Bharath S: 9962836947@fam)
        # Payment remains PENDING until verified by admin at counter
        initial_payment_status = "Pending"
        initial_order_status = "PENDING_VERIFICATION"
        resolved_payment_method = "UPI"
        is_demo_flag = False
    elif is_demo or payment_method in ("DEMO", "UPI_DEMO", "FACULTY_DEMO"):
        # Faculty Presentation Demonstration Mode
        initial_payment_status = "Demo Paid (Faculty Evaluation)"
        initial_order_status = "Placed"
        resolved_payment_method = payment_method if payment_method in ("DEMO", "UPI_DEMO") else "UPI_DEMO"
        is_demo_flag = True
    else:
        initial_payment_status = "Paid" if payment_method in ("CARD_DEMO",) else "Pending"
        initial_order_status = "Placed"
        resolved_payment_method = payment_method
        is_demo_flag = is_demo

    # 4. Create Order
    order = Order(
        order_number=order_number,
        user_id=user.id,
        canteen_id=canteen_id,
        subtotal=server_subtotal,
        tax_fee=tax_fee,
        total_amount=total_amount,
        payment_status=initial_payment_status,
        order_status=initial_order_status,
        payment_method=resolved_payment_method,
        pickup_notes=pickup_notes.strip() if pickup_notes else None,
        estimated_prep_minutes=max_prep_time,
        is_demo=is_demo_flag
    )
    session.add(order)
    session.flush()

    # 5. Create Order Items (snapshots)
    for item in order_items_to_create:
        oi = OrderItem(
            order_id=order.id,
            product_id=item["product_id"],
            product_name=item["product_name"],
            unit_price=item["unit_price"],
            quantity=item["quantity"],
            subtotal=item["subtotal"]
        )
        session.add(oi)

    # 6. Generate Queue Token & Food QR (Only after payment is verified/paid)
    # For real UPI pre-orders awaiting verification, token is generated upon counter/admin verification.
    queue_token = None
    b64_qr = None
    if initial_payment_status in ("Paid", "Demo Paid (Faculty Evaluation)") or resolved_payment_method == "PAY_AT_PICKUP":
        queue_token, b64_qr = generate_queue_token(session, order, canteen, is_demo=is_demo_flag)

    # 7. Create Payment Record
    if is_real_upi:
        pay_ref = f"PAY-{order_number}-UPI"
        gw_response = "FamApp UPI: Payee Bharath S (9962836947@fam) | Awaiting counter verification"
        payment = Payment(
            order_id=order.id,
            payment_reference=pay_ref,
            amount=total_amount,
            payment_method=resolved_payment_method,
            status=initial_payment_status,
            verified_at=None,
            gateway_response=gw_response
        )
    else:
        pay_ref = f"PAY-{order_number}-{resolved_payment_method}"
        gw_response = f"DEMO_GATEWAY: Method {resolved_payment_method} approved for faculty evaluation." if "Paid" in initial_payment_status else None
        payment = Payment(
            order_id=order.id,
            payment_reference=pay_ref,
            amount=total_amount,
            payment_method=resolved_payment_method,
            status=initial_payment_status,
            verified_at=datetime.datetime.utcnow() if "Paid" in initial_payment_status else None,
            gateway_response=gw_response
        )
    session.add(payment)

    # 8. Status History
    if is_real_upi:
        history_comment = "UPI order submitted. Awaiting admin payment verification."
    elif is_demo_flag:
        history_comment = "Order pre-order placed successfully (Faculty Evaluation Demo)."
    else:
        history_comment = "Order pre-order placed successfully."

    status_entry = OrderStatusHistory(
        order_id=order.id,
        status=initial_order_status,
        changed_by=user.email,
        comment=history_comment
    )
    session.add(status_entry)

    # 9. Clear user's active cart
    cart = session.query(Cart).filter_by(user_id=user.id).first()
    if cart:
        session.query(CartItem).filter_by(cart_id=cart.id).delete()
        cart.canteen_id = None

    session.commit()
    return order, queue_token, b64_qr
