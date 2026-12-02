import datetime
import os
from flask import Blueprint, request, jsonify, session
from sqlalchemy import func, desc
from werkzeug.utils import secure_filename

from backend.database import db_session
from backend.models import (
    Order, OrderItem, Payment, QueueToken, OrderStatusHistory,
    Canteen, Product, Inventory, User, AuditLog, Category, CartItem
)
from backend.auth import admin_required, log_audit
from backend.services.inventory_service import restock_product, restore_stock

admin_bp = Blueprint("admin_bp", __name__)

@admin_bp.route("/api/admin/dashboard", methods=["GET"])
@admin_required
def get_dashboard_metrics():
    s = db_session()
    today_start = datetime.datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    # 1. Canteens count
    total_canteens = s.query(Canteen).count()
    active_canteens = s.query(Canteen).filter_by(is_active=True).count()

    # 2. Today's Orders
    today_orders = s.query(Order).filter(Order.created_at >= today_start).all()
    today_orders_count = len(today_orders)

    # 3. Orders by Status
    status_counts = {
        "Placed": 0,
        "Accepted": 0,
        "Preparing": 0,
        "Ready for Pickup": 0,
        "Completed": 0,
        "Cancelled": 0
    }
    for ord_obj in today_orders:
        if ord_obj.order_status in status_counts:
            status_counts[ord_obj.order_status] += 1

    # 4. Financials
    today_verified_sales = sum(float(o.total_amount) for o in today_orders if o.payment_status == "Paid")
    today_pending_payments = sum(1 for o in today_orders if o.payment_status == "Pending")
    today_pending_amount = sum(float(o.total_amount) for o in today_orders if o.payment_status == "Pending")

    # 5. Low-stock products
    low_stock_items = s.query(Product).join(Inventory).filter(
        Product.is_active == True,
        Inventory.quantity <= Inventory.low_stock_threshold
    ).all()

    # 6. Sales by Canteen Today
    canteen_sales = []
    canteens = s.query(Canteen).filter_by(is_active=True).all()
    for c in canteens:
        c_orders = [o for o in today_orders if o.canteen_id == c.id]
        c_rev = sum(float(o.total_amount) for o in c_orders if o.payment_status == "Paid")
        canteen_sales.append({
            "canteen_id": c.id,
            "canteen_name": c.name,
            "canteen_code": c.code,
            "order_count": len(c_orders),
            "revenue": round(c_rev, 2)
        })

    # 7. Best-selling products (all-time top items)
    top_items_query = s.query(
        OrderItem.product_name,
        func.sum(OrderItem.quantity).label("total_sold"),
        func.sum(OrderItem.subtotal).label("total_revenue")
    ).group_by(OrderItem.product_name)\
     .order_by(desc("total_sold"))\
     .limit(6).all()

    top_items = [{
        "name": row[0],
        "quantity_sold": int(row[1] or 0),
        "revenue": float(row[2] or 0)
    } for row in top_items_query]

    return jsonify({
        "success": True,
        "metrics": {
            "total_canteens": total_canteens,
            "active_canteens": active_canteens,
            "today_orders": today_orders_count,
            "pending_orders": status_counts["Placed"] + status_counts["Accepted"],
            "preparing_orders": status_counts["Preparing"],
            "ready_orders": status_counts["Ready for Pickup"],
            "completed_orders": status_counts["Completed"],
            "cancelled_orders": status_counts["Cancelled"],
            "today_verified_sales": round(today_verified_sales, 2),
            "today_pending_payments": today_pending_payments,
            "today_pending_amount": round(today_pending_amount, 2),
            "low_stock_count": len(low_stock_items),
        },
        "low_stock_preview": [p.to_dict() for p in low_stock_items[:5]],
        "sales_by_canteen": canteen_sales,
        "top_selling_items": top_items
    })


@admin_bp.route("/api/admin/orders", methods=["GET"])
@admin_required
def get_admin_orders():
    s = db_session()
    q = s.query(Order)

    canteen_id = request.args.get("canteen_id")
    order_status = request.args.get("status")
    payment_status = request.args.get("payment_status")
    search = request.args.get("search", "").strip()
    is_demo_param = request.args.get("is_demo")

    if canteen_id:
        q = q.filter(Order.canteen_id == int(canteen_id))
    if order_status:
        q = q.filter(Order.order_status == order_status)
    if payment_status:
        q = q.filter(Order.payment_status == payment_status)
    if is_demo_param is not None and is_demo_param != "":
        q = q.filter(Order.is_demo == (is_demo_param.lower() in ("true", "1")))
    if search:
        q = q.outerjoin(QueueToken).outerjoin(Payment).outerjoin(User).filter(
            (Order.order_number.ilike(f"%{search}%")) |
            (QueueToken.token_number.ilike(f"%{search}%")) |
            (Payment.payment_reference.ilike(f"%{search}%")) |
            (User.full_name.ilike(f"%{search}%"))
        )

    orders = q.order_by(Order.created_at.desc()).limit(100).all()
    return jsonify({
        "success": True,
        "count": len(orders),
        "orders": [o.to_dict() for o in orders]
    })


@admin_bp.route("/api/admin/orders/<int:order_id>/status", methods=["POST"])
@admin_required
def update_order_status(order_id):
    data = request.get_json() or {}
    new_status = data.get("status")

    allowed_statuses = ["Placed", "Confirmed", "Verified", "Accepted", "Preparing", "Ready for Pickup", "Collected", "Completed", "Cancelled"]
    if new_status not in allowed_statuses:
        return jsonify({"success": False, "error": f"Invalid status '{new_status}'"}), 400

    s = db_session()
    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    old_status = order.order_status
    order.order_status = new_status
    admin_email = session.get("admin_email") or session.get("user_email", "admin")

    # If cancelled by admin, restore stock
    if new_status == "Cancelled" and old_status != "Cancelled":
        for item in order.items:
            restore_stock(s, item.product_id, item.quantity, order.order_number, reason="ADMIN_CANCELLED_ORDER")

    # If marked Ready for Pickup or Collected, flag queue token
    if new_status in ("Ready for Pickup", "Collected", "Completed") and order.queue_token:
        order.queue_token.is_called = True

    history = OrderStatusHistory(
        order_id=order.id,
        status=new_status,
        changed_by=admin_email,
        comment=data.get("comment", f"Status changed from {old_status} to {new_status} by admin")
    )
    s.add(history)
    s.commit()

    log_audit("ORDER_STATUS_UPDATE", "ORDER", order.id, f"Order {order.order_number} status updated to {new_status}")

    allowed_transitions = {
        "Placed": ["Verified", "Collected", "Cancelled"],
        "Confirmed": ["Verified", "Collected", "Cancelled"],
        "Verified": ["Collected", "Cancelled"],
        "Accepted": ["Verified", "Collected", "Cancelled"],
        "Preparing": ["Verified", "Collected", "Cancelled"],
        "Ready for Pickup": ["Collected", "Cancelled"],
        "Collected": [],
        "Completed": [],
        "Cancelled": []
    }
    order_dict = order.to_dict()
    order_dict["allowed_next_actions"] = allowed_transitions.get(order.order_status, [])
    order_dict["is_already_collected"] = order.order_status in ("Collected", "Completed")
    order_dict["is_cancelled"] = order.order_status == "Cancelled"

    return jsonify({
        "success": True,
        "message": f"Order status updated to {new_status}",
        "order": order_dict
    })


@admin_bp.route("/api/admin/orders/<int:order_id>/payment", methods=["POST"])
@admin_required
def update_order_payment(order_id):
    data = request.get_json() or {}
    new_status = data.get("payment_status", "Paid")

    if new_status not in ("Paid", "Pending", "Failed"):
        return jsonify({"success": False, "error": "Invalid payment status"}), 400

    s = db_session()
    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    order.payment_status = new_status

    # Update payment records
    for p in order.payments:
        p.status = new_status
        if new_status == "Paid":
            p.verified_at = datetime.datetime.utcnow()

    s.commit()
    log_audit("ORDER_PAYMENT_UPDATE", "ORDER", order.id, f"Payment marked as {new_status} for {order.order_number}")

    return jsonify({
        "success": True,
        "message": f"Payment status updated to {new_status}",
        "order": order.to_dict()
    })


@admin_bp.route("/api/admin/orders/<int:order_id>/verify-payment", methods=["POST"])
@admin_required
def verify_order_payment(order_id):
    s = db_session()
    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    data = request.get_json() or {}
    action = data.get("action", "approve").lower()
    notes = data.get("notes", "").strip()
    admin_email = session.get("admin_email") or session.get("user_email", "admin")

    if action == "approve":
        order.payment_status = "Paid"
        if order.order_status in ("PENDING_VERIFICATION", "Pending"):
            order.order_status = "Placed"

        now = datetime.datetime.utcnow()
        for p in order.payments:
            p.status = "Paid"
            p.verified_at = now
            if notes:
                p.gateway_response = f"{p.gateway_response or ''} | Verified: {notes}".strip()

        # Generate Queue Token and Food QR if not yet created
        if not order.queue_token:
            from backend.services.queue_service import generate_queue_token
            canteen = s.query(Canteen).filter_by(id=order.canteen_id).first()
            queue_token, b64_qr = generate_queue_token(s, order, canteen, is_demo=order.is_demo)

        history = OrderStatusHistory(
            order_id=order.id,
            status=order.order_status,
            changed_by=admin_email,
            comment=f"Payment verified and approved by admin ({admin_email}). {notes}".strip()
        )
        s.add(history)
        s.commit()

        log_audit("PAYMENT_VERIFIED", "ORDER", order.id, f"Payment for Order {order.order_number} verified and approved by {admin_email}")

        return jsonify({
            "success": True,
            "message": f"Payment for Order #{order.order_number} verified successfully.",
            "order": order.to_dict()
        })

    elif action == "reject":
        order.payment_status = "Failed"
        order.order_status = "Cancelled"

        for p in order.payments:
            p.status = "Failed"
            if notes:
                p.gateway_response = f"{p.gateway_response or ''} | Rejected: {notes}".strip()

        # Restore inventory
        for item in order.items:
            restore_stock(s, item.product_id, item.quantity, order.order_number, reason="PAYMENT_REJECTED_BY_ADMIN")

        history = OrderStatusHistory(
            order_id=order.id,
            status="Cancelled",
            changed_by=admin_email,
            comment=f"Payment rejected by admin ({admin_email}). Reason: {notes or 'Payment verification failed'}"
        )
        s.add(history)
        s.commit()

        log_audit("PAYMENT_REJECTED", "ORDER", order.id, f"Payment for Order {order.order_number} rejected by {admin_email}")

        return jsonify({
            "success": True,
            "message": f"Payment for Order #{order.order_number} marked as Rejected. Order cancelled and inventory restored.",
            "order": order.to_dict()
        })

    else:
        return jsonify({"success": False, "error": f"Invalid action '{action}'. Must be 'approve' or 'reject'."}), 400


@admin_bp.route("/api/admin/scanner/verify", methods=["POST"])
@admin_required
def verify_scanned_qr():
    """
    Validates QR code payload or manually entered token.
    Supports:
      - Full QR payload: REC-TOKEN:REC-BB-001|ORD:REC-ORD-20261025-0001|CANTEEN:BB|TIME:...
      - Plain Queue Token: REC-BB-001, REC-DEMO-001, etc.
      - Plain Order Number: REC-ORD-20261025-0001
      - Raw Database ID: 23
    Returns complete order, items, current statuses, audit history, and allowable actions.
    """
    data = request.get_json() or {}
    raw_input = data.get("qr_data", "").strip()

    if not raw_input:
        return jsonify({"success": False, "error": "QR code data or token number is required"}), 400

    # Explicitly catch UPI payment QR codes and provide clear instruction without querying database
    if "upi://" in raw_input.lower() or "upi:" in raw_input.lower():
        return jsonify({
            "success": False,
            "is_payment_qr": True,
            "error": "This is a payment QR. Please scan the Order QR from the student's receipt."
        }), 400

    extracted_token = None
    extracted_ord = None

    if "REC-TOKEN:" in raw_input or "ORD:" in raw_input:
        parts = raw_input.split("|")
        for p in parts:
            if p.startswith("REC-TOKEN:"):
                extracted_token = p.replace("REC-TOKEN:", "").strip()
            elif p.startswith("ORD:"):
                extracted_ord = p.replace("ORD:", "").strip()

    search_token = extracted_token or raw_input
    search_ord = extracted_ord or raw_input

    s = db_session()
    order = None

    # 1. Search QueueToken by token_number (case-insensitive)
    if search_token:
        qt = s.query(QueueToken).filter(func.upper(QueueToken.token_number) == search_token.upper()).first()
        if qt and qt.order:
            order = qt.order

    # 2. Search Order by order_number (case-insensitive)
    if not order and search_ord:
        order = s.query(Order).filter(func.upper(Order.order_number) == search_ord.upper()).first()

    # 3. Search QueueToken by exact raw qr_data
    if not order:
        qt = s.query(QueueToken).filter(QueueToken.qr_data == raw_input).first()
        if qt and qt.order:
            order = qt.order

    # 4. Search by numeric Order.id fallback
    if not order and raw_input.isdigit():
        order = s.query(Order).filter_by(id=int(raw_input)).first()

    if not order:
        return jsonify({
            "success": False,
            "error": f"Invalid or unrecognized QR token: '{raw_input}'. No matching order found in the REC Canteen database."
        }), 404

    # Auto-transition 'Placed' / 'Confirmed' to 'Verified' upon valid counter QR scan
    admin_email = session.get("admin_email") or session.get("user_email", "admin")
    just_verified = False
    if order.order_status in ("Placed", "Confirmed"):
        order.order_status = "Verified"
        if order.queue_token:
            order.queue_token.is_called = True
        history = OrderStatusHistory(
            order_id=order.id,
            status="Verified",
            changed_by=admin_email,
            comment="Verified at counter via QR scan by canteen staff"
        )
        s.add(history)
        s.commit()
        just_verified = True
        log_audit("ORDER_COUNTER_VERIFIED", "ORDER", order.id, f"Order {order.order_number} verified at counter via QR scan")

    # Determine allowable transitions based on current status
    allowed_transitions = {
        "Placed": ["Verified", "Collected", "Cancelled"],
        "Confirmed": ["Verified", "Collected", "Cancelled"],
        "Verified": ["Collected", "Cancelled"],
        "Accepted": ["Verified", "Collected", "Cancelled"],
        "Preparing": ["Verified", "Collected", "Cancelled"],
        "Ready for Pickup": ["Collected", "Cancelled"],
        "Collected": [],
        "Completed": [],
        "Cancelled": []
    }
    allowed_next_actions = allowed_transitions.get(order.order_status, [])
    is_already_collected = order.order_status in ("Collected", "Completed")
    is_cancelled = order.order_status == "Cancelled"

    order_dict = order.to_dict()
    order_dict["allowed_next_actions"] = allowed_next_actions
    order_dict["is_already_collected"] = is_already_collected
    order_dict["is_cancelled"] = is_cancelled
    order_dict["is_verified"] = order.order_status == "Verified"

    from backend.services.queue_service import calculate_queue_position
    queue_data = calculate_queue_position(order, s)
    order_dict.update(queue_data)
    order_dict["canteen_location"] = order.canteen.location if order.canteen else ""
    order_dict["student_department"] = order.user.department if order.user else ""
    order_dict["student_batch"] = order.user.batch if order.user else ""
    order_dict["student_year"] = order.user.year if order.user else ""

    order_dict["history"] = [
        {
            "status": h.status,
            "changed_by": h.changed_by,
            "comment": h.comment,
            "created_at": h.created_at.isoformat() if h.created_at else None
        } for h in order.status_history
    ]

    log_audit("ADMIN_QR_VERIFY", "ORDER", order.id, f"Verified token for order {order.order_number}")

    return jsonify({
        "success": True,
        "message": f"Successfully verified {order.queue_token.token_number if order.queue_token else order.order_number}",
        "order": order_dict
    })


@admin_bp.route("/api/admin/inventory", methods=["GET"])
@admin_required
def get_inventory():
    s = db_session()
    canteen_id = request.args.get("canteen_id")
    low_stock_only = request.args.get("low_stock")

    q = s.query(Product).join(Inventory)
    if canteen_id:
        q = q.filter(Product.canteen_id == int(canteen_id))
    if low_stock_only and low_stock_only.lower() in ("true", "1"):
        q = q.filter(Inventory.quantity <= Inventory.low_stock_threshold)

    products = q.order_by(Product.canteen_id.asc(), Product.id.asc()).all()

    inv_list = []
    for p in products:
        d = p.to_dict()
        inv_list.append(d)

    return jsonify({
        "success": True,
        "count": len(inv_list),
        "inventory": inv_list
    })


@admin_bp.route("/api/admin/inventory/restock", methods=["POST"])
@admin_required
def restock_item():
    data = request.get_json() or {}
    product_id = data.get("product_id")
    quantity = int(data.get("quantity", 0))

    if not product_id or quantity <= 0:
        return jsonify({"success": False, "error": "Invalid product or quantity"}), 400

    s = db_session()
    product = s.query(Product).filter_by(id=product_id).first()
    if not product:
        return jsonify({"success": False, "error": "Product not found"}), 404

    admin_email = session.get("admin_email") or session.get("user_email", "admin")
    inv = restock_product(s, product_id, quantity, admin_email)
    s.commit()

    log_audit("RESTOCK_PRODUCT", "PRODUCT", product.id, f"Restocked {product.name} by +{quantity} units (Total: {inv.quantity})")

    return jsonify({
        "success": True,
        "message": f"Successfully added {quantity} units to '{product.name}'. New stock: {inv.quantity}",
        "inventory": inv.to_dict()
    })


@admin_bp.route("/api/admin/products", methods=["GET", "POST", "PUT", "DELETE"])
@admin_bp.route("/api/admin/products/<int:product_id>", methods=["DELETE"])
@admin_required
def manage_products(product_id=None):
    s = db_session()

    if request.method == "GET":
        products = s.query(Product).order_by(Product.id.asc()).all()
        return jsonify({"success": True, "products": [p.to_dict() for p in products]})

    data = request.get_json(silent=True) or {}

    if request.method == "DELETE":
        target_id = product_id or data.get("id") or request.args.get("id")
        if not target_id:
            return jsonify({"success": False, "error": "Product ID is required for deletion."}), 400
        p = s.query(Product).filter_by(id=int(target_id)).first()
        if not p:
            return jsonify({"success": False, "error": "Product not found"}), 404

        prod_name = p.name
        prod_canteen = p.canteen_id
        # Delete related cart items if any
        s.query(CartItem).filter_by(product_id=p.id).delete()
        s.delete(p)
        s.commit()

        log_audit("PRODUCT_DELETED", "PRODUCT", int(target_id), f"Deleted product {prod_name} from canteen #{prod_canteen}")
        return jsonify({"success": True, "message": f"Product '{prod_name}' deleted successfully."})

    if request.method == "POST":
        canteen_id = data.get("canteen_id")
        category_id = data.get("category_id")
        name = data.get("name", "").strip()
        price = float(data.get("price", 0))
        discount_price = float(data.get("discount_price")) if data.get("discount_price") else None
        description = data.get("description", "")
        is_veg = bool(data.get("is_veg", True))
        prep_time = int(data.get("prep_time_minutes", 10))
        image_url = data.get("image_url", "/images/food/default.jpg")
        stock = int(data.get("stock", 40))

        if not canteen_id or not name or price <= 0:
            return jsonify({"success": False, "error": "Canteen, name, and a valid positive price are required."}), 400

        p = Product(
            canteen_id=int(canteen_id),
            category_id=int(category_id) if category_id else None,
            name=name,
            description=description,
            price=price,
            discount_price=discount_price,
            is_veg=is_veg,
            prep_time_minutes=prep_time,
            image_url=image_url,
            is_active=True
        )
        s.add(p)
        s.flush()

        inv = Inventory(product_id=p.id, quantity=stock, low_stock_threshold=10)
        s.add(inv)
        s.commit()

        log_audit("PRODUCT_CREATED", "PRODUCT", p.id, f"Created new product {p.name} for canteen #{canteen_id}")
        return jsonify({"success": True, "message": f"Product '{p.name}' added successfully to catalog.", "product": p.to_dict()}), 201

    if request.method == "PUT":
        target_id = product_id or data.get("id")
        p = s.query(Product).filter_by(id=target_id).first()
        if not p:
            return jsonify({"success": False, "error": "Product not found"}), 404

        if "name" in data: p.name = data["name"].strip()
        if "canteen_id" in data and data["canteen_id"]: p.canteen_id = int(data["canteen_id"])
        if "category_id" in data: p.category_id = int(data["category_id"]) if data["category_id"] else None
        if "description" in data: p.description = data["description"]
        if "price" in data: p.price = float(data["price"])
        if "discount_price" in data: p.discount_price = float(data["discount_price"]) if data["discount_price"] else None
        if "is_veg" in data: p.is_veg = bool(data["is_veg"])
        if "prep_time_minutes" in data: p.prep_time_minutes = int(data["prep_time_minutes"])
        if "is_active" in data: p.is_active = bool(data["is_active"])
        if "image_url" in data and data["image_url"]: p.image_url = data["image_url"]

        if "stock" in data and p.inventory:
            p.inventory.quantity = int(data["stock"])
            p.inventory.is_sold_out = p.inventory.quantity <= 0

        s.commit()
        log_audit("PRODUCT_UPDATED", "PRODUCT", p.id, f"Updated product {p.name}")
        return jsonify({"success": True, "message": "Product updated.", "product": p.to_dict()})


@admin_bp.route("/api/admin/categories", methods=["GET"])
@admin_required
def get_admin_categories():
    s = db_session()
    categories = s.query(Category).order_by(Category.id.asc()).all()
    return jsonify({
        "success": True,
        "categories": [c.to_dict() for c in categories]
    })


@admin_bp.route("/api/admin/products/upload-image", methods=["POST"])
@admin_required
def upload_product_image():
    if "image" not in request.files and "file" not in request.files:
        return jsonify({"success": False, "error": "No image file provided in upload."}), 400

    file = request.files.get("image") or request.files.get("file")
    if not file or not file.filename:
        return jsonify({"success": False, "error": "No selected file."}), 400

    allowed_exts = {".jpg", ".jpeg", ".png", ".webp"}
    _, ext = os.path.splitext(file.filename.lower())
    if ext not in allowed_exts:
        return jsonify({"success": False, "error": f"Invalid format '{ext}'. Allowed: JPG, PNG, WEBP."}), 400

    from backend.config import Config
    food_dir = os.path.join(Config.FRONTEND_DIR, "images", "food")
    os.makedirs(food_dir, exist_ok=True)

    clean_base = secure_filename(file.filename)
    if not clean_base:
        clean_base = f"food_{int(datetime.datetime.utcnow().timestamp())}{ext}"
    else:
        # Prepend timestamp if needed to avoid conflicts
        clean_base = f"{int(datetime.datetime.utcnow().timestamp())}_{clean_base}"

    target_path = os.path.join(food_dir, clean_base)
    file.save(target_path)

    rel_url = f"/images/food/{clean_base}"
    return jsonify({
        "success": True,
        "message": "Image uploaded successfully.",
        "image_url": rel_url,
        "filename": clean_base
    })


@admin_bp.route("/api/admin/canteens", methods=["GET", "POST", "PUT"])
@admin_required
def manage_canteens():
    s = db_session()
    if request.method == "GET":
        canteens = s.query(Canteen).order_by(Canteen.id.asc()).all()
        return jsonify({"success": True, "canteens": [c.to_dict(include_product_count=True) for c in canteens]})

    data = request.get_json() or {}
    if request.method == "POST":
        name = data.get("name", "").strip()
        slug = data.get("slug", "").strip().lower()
        code = data.get("code", "").strip().upper()
        location = data.get("location", "").strip()
        if not name or not slug or not code or not location:
            return jsonify({"success": False, "error": "Name, slug, code, and location are required."}), 400

        cant = Canteen(
            name=name, slug=slug, code=code, location=location,
            tagline=data.get("tagline", ""),
            description=data.get("description", ""),
            opening_time=data.get("opening_time", "08:00 AM"),
            closing_time=data.get("closing_time", "05:30 PM"),
            image_url=data.get("image_url", "/images/canteens/default.jpg"),
            is_active=True,
            is_open=bool(data.get("is_open", True))
        )
        s.add(cant)
        s.commit()
        log_audit("CANTEEN_CREATED", "CANTEEN", cant.id, f"Added canteen {cant.name} ({cant.code})")
        return jsonify({"success": True, "canteen": cant.to_dict()}), 201

    if request.method == "PUT":
        canteen_id = data.get("id")
        cant = s.query(Canteen).filter_by(id=canteen_id).first()
        if not cant:
            return jsonify({"success": False, "error": "Canteen not found"}), 404

        if "name" in data: cant.name = data["name"].strip()
        if "tagline" in data: cant.tagline = data["tagline"].strip()
        if "location" in data: cant.location = data["location"].strip()
        if "opening_time" in data: cant.opening_time = data["opening_time"].strip()
        if "closing_time" in data: cant.closing_time = data["closing_time"].strip()
        if "is_active" in data: cant.is_active = bool(data["is_active"])
        if "is_open" in data: cant.is_open = bool(data["is_open"])

        s.commit()
        log_audit("CANTEEN_UPDATED", "CANTEEN", cant.id, f"Updated canteen {cant.name}")
        return jsonify({"success": True, "canteen": cant.to_dict()})


@admin_bp.route("/api/admin/canteens/<int:canteen_id>/status", methods=["POST"])
@admin_bp.route("/api/admin/canteens/<int:canteen_id>/toggle-status", methods=["POST"])
@admin_required
def toggle_canteen_status(canteen_id):
    s = db_session()
    canteen = s.query(Canteen).filter_by(id=canteen_id).first()
    if not canteen:
        return jsonify({"success": False, "error": "Canteen not found"}), 404

    data = request.get_json(silent=True) or {}
    if "is_open" in data:
        canteen.is_open = bool(data["is_open"])
    else:
        canteen.is_open = not bool(canteen.is_open)

    s.commit()
    status_str = "OPEN" if canteen.is_open else "CLOSED"
    admin_email = session.get("admin_email") or session.get("user_email", "admin")
    log_audit("CANTEEN_STATUS_TOGGLE", "CANTEEN", canteen.id, f"{canteen.name} status changed to {status_str} by {admin_email}")
    return jsonify({
        "success": True,
        "message": f"{canteen.name} is now {status_str}.",
        "is_open": canteen.is_open,
        "canteen": canteen.to_dict()
    })


@admin_bp.route("/api/admin/reports", methods=["GET"])
@admin_required
def get_reports():
    s = db_session()

    # Overall Total Revenue
    total_revenue = s.query(func.sum(Order.total_amount)).filter(Order.payment_status == "Paid").scalar() or 0
    total_orders = s.query(func.count(Order.id)).scalar() or 0

    # Canteen Revenue & Volume Breakdown
    breakdown = s.query(
        Canteen.name,
        Canteen.code,
        func.count(Order.id).label("total_orders"),
        func.sum(Order.total_amount).label("gross_revenue")
    ).join(Order, Canteen.id == Order.canteen_id)\
     .group_by(Canteen.name, Canteen.code)\
     .order_by(desc("gross_revenue")).all()

    canteen_report = [{
        "name": row[0],
        "code": row[1],
        "orders": int(row[2] or 0),
        "revenue": float(row[3] or 0)
    } for row in breakdown]

    # Best-selling products
    best_sellers = s.query(
        OrderItem.product_name,
        func.sum(OrderItem.quantity).label("units_sold"),
        func.sum(OrderItem.subtotal).label("revenue")
    ).group_by(OrderItem.product_name)\
     .order_by(desc("units_sold"))\
     .limit(10).all()

    top_items = [{
        "product_name": row[0],
        "units_sold": int(row[1] or 0),
        "revenue": float(row[2] or 0)
    } for row in best_sellers]

    return jsonify({
        "success": True,
        "summary": {
            "total_lifetime_revenue": round(float(total_revenue), 2),
            "total_lifetime_orders": total_orders
        },
        "canteens": canteen_report,
        "top_products": top_items
    })


@admin_bp.route("/api/admin/students", methods=["GET"])
@admin_required
def get_students():
    s = db_session()
    students = s.query(User).filter(User.roles.any(name="student")).all()

    student_list = []
    for st in students:
        order_count = s.query(func.count(Order.id)).filter(Order.user_id == st.id).scalar() or 0
        total_spent = s.query(func.sum(Order.total_amount)).filter(Order.user_id == st.id, Order.payment_status == "Paid").scalar() or 0
        student_list.append({
            "id": st.id,
            "full_name": st.full_name,
            "email": st.email,
            "phone": st.phone,
            "student_id": st.student_id,
            "department": st.department,
            "year": st.year,
            "order_count": order_count,
            "total_spent": round(float(total_spent), 2)
        })

    return jsonify({
        "success": True,
        "students": student_list
    })


@admin_bp.route("/api/admin/audit-logs", methods=["GET"])
@admin_required
def get_audit_logs():
    s = db_session()
    logs = s.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    return jsonify({
        "success": True,
        "logs": [l.to_dict() for l in logs]
    })




@admin_bp.route("/api/admin/payments", methods=["GET"])
@admin_required
def get_admin_payments():
    s = db_session()
    orders = s.query(Order).order_by(Order.created_at.desc()).limit(100).all()
    payments_data = []
    for o in orders:
        first_pay = o.payments[0] if o.payments else None
        payments_data.append({
            "order_id": o.id,
            "order_number": o.order_number,
            "payment_reference": first_pay.payment_reference if first_pay else f"PAY-{o.order_number.replace('REC-ORD-', '')}",
            "amount": float(o.total_amount),
            "payment_method": o.payment_method,
            "payment_status": o.payment_status,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "verified_at": first_pay.verified_at.isoformat() if (first_pay and hasattr(first_pay, 'verified_at') and first_pay.verified_at) else (o.created_at.isoformat() if o.payment_status == 'Paid' else None),
            "canteen_name": o.canteen.name if o.canteen else "Campus Outlet",
            "student_name": o.user.full_name if o.user else "Student"
        })
    return jsonify({
        "success": True,
        "count": len(payments_data),
        "payments": payments_data
    })
