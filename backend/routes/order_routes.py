import os
from flask import Blueprint, request, jsonify, session
from backend.database import db_session
from backend.models import Order, Cart, QueueToken, Canteen, OrderStatusHistory, Product, User
from backend.auth import login_required, log_audit, get_current_student_id, get_current_admin_id
from backend.services.order_service import create_order
from backend.services.inventory_service import restore_stock

order_bp = Blueprint("order_bp", __name__)

@order_bp.route("/api/orders/checkout", methods=["POST"])
@login_required
def checkout():
    user_id = get_current_student_id()
    s = db_session()

    user = s.query(User).filter_by(id=user_id).first()
    if not user:
        return jsonify({"success": False, "error": "Student account not found."}), 401

    data = request.get_json() or {}
    payment_method = data.get("payment_method", "UPI")
    pickup_notes = data.get("pickup_notes", "")
    is_demo = bool(data.get("is_demo", False) or "demo" in payment_method.lower())

    items_input = data.get("items", [])
    canteen_id = data.get("canteen_id")

    # If items not provided in payload, retrieve from user's active database cart
    cart = s.query(Cart).filter_by(user_id=user_id).first()
    if not items_input:
        if cart and cart.items and len(cart.items) > 0:
            canteen_id = cart.canteen_id
            items_input = [{"product_id": ci.product_id, "quantity": ci.quantity} for ci in cart.items]
        else:
            return jsonify({"success": False, "error": "Cart is empty. Please add items before checking out."}), 400

    # Ensure canteen_id is resolved from items if needed
    if not canteen_id and items_input:
        first_pid = items_input[0].get("product_id") or items_input[0].get("id")
        first_prod = s.query(Product).filter_by(id=first_pid).first()
        if first_prod:
            canteen_id = first_prod.canteen_id

    if not canteen_id:
        return jsonify({"success": False, "error": "Invalid cart state. No canteen specified."}), 400

    canteen = s.query(Canteen).filter_by(id=canteen_id).first()
    if not canteen:
        return jsonify({"success": False, "error": "Canteen not found."}), 404

    # Enforce canteen open status (admin-controlled availability)
    if not canteen.is_currently_open():
        return jsonify({
            "success": False,
            "error": f"{canteen.name} is currently closed. Ordering is unavailable while this outlet is closed."
        }), 400

    # Normalize items_input format
    normalized_items = []
    for item in items_input:
        pid = item.get("product_id") or item.get("id")
        qty = int(item.get("quantity", 1))
        if pid and qty > 0:
            normalized_items.append({"product_id": pid, "quantity": qty})

    if not normalized_items:
        return jsonify({"success": False, "error": "Cart is empty. Please add items before checking out."}), 400

    try:
        order, queue_token, b64_qr = create_order(
            session=s,
            user=user,
            canteen_id=canteen_id,
            items_input=normalized_items,
            payment_method=payment_method,
            pickup_notes=pickup_notes,
            is_demo=is_demo
        )

        token_num = queue_token.token_number if queue_token else None
        log_audit(
            action="ORDER_PLACED",
            entity_type="ORDER",
            entity_id=order.id,
            details=f"Order {order.order_number} created with token {token_num or 'PENDING_VERIFICATION'} (Amount: INR {order.total_amount})"
        )

        if queue_token:
            return jsonify({
                "success": True,
                "message": "Order placed successfully! Your queue token has been generated.",
                "order": order.to_dict(),
                "token": queue_token.token_number,
                "qr_code_b64": b64_qr,
                "is_pending_verification": False
            }), 201
        else:
            return jsonify({
                "success": True,
                "message": "UPI payment details submitted! Your order is pending verification by the canteen counter admin.",
                "order": order.to_dict(),
                "token": None,
                "qr_code_b64": None,
                "is_pending_verification": True
            }), 201

    except ValueError as ve:
        s.rollback()
        return jsonify({"success": False, "error": str(ve)}), 400
    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Checkout failed: {str(e)}"}), 500


@order_bp.route("/api/orders/preview-qr", methods=["GET"])
def preview_checkout_qr():
    """Returns official FamApp Static Payment QR and payee details (Bharath S: 9962836947@fam)"""
    import base64
    from backend.config import Config
    amount = request.args.get("amount", "0.00")
    canteen = request.args.get("canteen", "REC Canteen")
    qr_static_path = os.path.join(Config.FRONTEND_DIR, "images", "payment", "bharath_famapp_upi_qr.png")
    b64_qr = None
    if os.path.exists(qr_static_path):
        with open(qr_static_path, "rb") as f:
            b64_qr = f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"

    upi_payload = f"upi://pay?pa=9962836947@fam&pn=Bharath%20S&am={amount}&cu=INR&tn={canteen.replace(' ', '%20')}"

    return jsonify({
        "success": True,
        "qr_image_url": "/images/payment/bharath_famapp_upi_qr.png",
        "qr_code_b64": b64_qr,
        "payload": upi_payload,
        "payee_name": "Bharath S",
        "upi_id": "9962836947@fam",
        "instructions": "Scan using GPay, PhonePe, Paytm or FamApp.",
        "is_static": True
    })


@order_bp.route("/api/orders/<int:order_id>/payment-status", methods=["GET"])
@login_required
def get_order_payment_status(order_id):
    user_id = get_current_student_id()
    admin_id = get_current_admin_id()
    s = db_session()

    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    is_admin = bool(admin_id or session.get("is_admin", False))
    if order.user_id != user_id and not is_admin:
        return jsonify({"success": False, "error": "Unauthorized"}), 403

    return jsonify({
        "success": True,
        "order_id": order.id,
        "order_number": order.order_number,
        "payment_status": order.payment_status,
        "order_status": order.order_status,
        "is_paid": order.payment_status in ("Paid", "Demo Paid (Faculty Evaluation)"),
        "is_pending": order.payment_status == "Pending",
        "is_rejected": order.payment_status == "Failed",
        "token": order.queue_token.token_number if order.queue_token else None,
        "qr_image_url": order.queue_token.qr_image_url if order.queue_token else None,
        "receipt_url": f"/receipt/{order.id}"
    })


@order_bp.route("/api/orders", methods=["GET"])
@login_required
def get_student_orders():
    user_id = get_current_student_id()
    s = db_session()

    orders = s.query(Order).filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    return jsonify({
        "success": True,
        "orders": [o.to_dict() for o in orders]
    })


@order_bp.route("/api/orders/<int:order_id>", methods=["GET"])
@login_required
def get_order_detail(order_id):
    user_id = get_current_student_id()
    admin_id = get_current_admin_id()
    s = db_session()

    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    # Allow student who placed order or admin to view
    is_admin = bool(admin_id or session.get("is_admin", False))
    if order.user_id != user_id and not is_admin:
        return jsonify({"success": False, "error": "Unauthorized access to order"}), 403

    # Ensure persistent QR image exists on disk for Order QR pass
    if order.queue_token and order.queue_token.qr_data:
        from backend.config import Config
        qr_file = os.path.join(Config.QR_FOLDER, f"{order.queue_token.token_number}.png")
        if not os.path.exists(qr_file):
            import qrcode
            os.makedirs(Config.QR_FOLDER, exist_ok=True)
            qr = qrcode.QRCode(version=1, box_size=8, border=3)
            qr.add_data(order.queue_token.qr_data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="#3E1B5B", back_color="white")
            img.save(qr_file)

    order_dict = order.to_dict()
    order_dict["history"] = [h.to_dict() for h in order.status_history]

    from backend.services.queue_service import calculate_queue_position
    queue_data = calculate_queue_position(order, s)
    order_dict.update(queue_data)

    return jsonify({
        "success": True,
        "order": order_dict
    })


@order_bp.route("/api/orders/<int:order_id>/cancel", methods=["POST"])
@login_required
def cancel_order(order_id):
    user_id = get_current_student_id()
    admin_id = get_current_admin_id()
    s = db_session()

    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    is_admin = bool(admin_id or session.get("is_admin", False))
    if order.user_id != user_id and not is_admin:
        return jsonify({"success": False, "error": "Unauthorized"}), 403

    # Can only cancel if Placed or Accepted
    if order.order_status not in ("Placed", "Accepted"):
        return jsonify({
            "success": False,
            "error": f"Cannot cancel order in '{order.order_status}' state. Kitchen preparation has already commenced."
        }), 400

    try:
        # Restore inventory
        for item in order.items:
            restore_stock(s, item.product_id, item.quantity, order.order_number, reason="ORDER_CANCELLED_BY_STUDENT")

        order.order_status = "Cancelled"
        
        status_entry = OrderStatusHistory(
            order_id=order.id,
            status="Cancelled",
            changed_by=session.get("user_email", "student"),
            comment="Order cancelled by user."
        )
        s.add(status_entry)
        s.commit()

        log_audit("ORDER_CANCELLED", "ORDER", order.id, f"Order {order.order_number} cancelled and stock restored")

        return jsonify({
            "success": True,
            "message": "Order has been cancelled and reserved items restored to inventory.",
            "order": order.to_dict()
        })

    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Cancellation error: {str(e)}"}), 500


@order_bp.route("/api/queue/live", methods=["GET"])
def get_live_queue():
    """Public live queue display board without exposing student private details."""
    s = db_session()
    canteens = s.query(Canteen).filter_by(is_active=True).all()

    queue_board = []
    for c in canteens:
        # Fetch active orders for this canteen
        active_orders = s.query(Order).filter(
            Order.canteen_id == c.id,
            Order.order_status.in_(["Placed", "Accepted", "Preparing", "Ready for Pickup"])
        ).order_by(Order.created_at.asc()).all()

        ready_tokens = []
        preparing_tokens = []
        waiting_tokens = []

        for ord_obj in active_orders:
            tok = ord_obj.queue_token.token_number if ord_obj.queue_token else None
            if not tok:
                continue
            if ord_obj.order_status == "Ready for Pickup":
                ready_tokens.append(tok)
            elif ord_obj.order_status in ("Accepted", "Preparing"):
                preparing_tokens.append(tok)
            else:
                waiting_tokens.append(tok)

        queue_board.append({
            "canteen_id": c.id,
            "canteen_name": c.name,
            "canteen_code": c.code,
            "ready_for_pickup": ready_tokens,
            "now_preparing": preparing_tokens,
            "in_queue": waiting_tokens,
            "queue_length": len(waiting_tokens) + len(preparing_tokens),
            "estimated_wait_time_minutes": max(5, (len(preparing_tokens) + len(waiting_tokens)) * 4)
        })

    return jsonify({
        "success": True,
        "canteens_queue": queue_board
    })


# ========================================================
# FACULTY PRESENTATION & DEMO MODE ENDPOINTS
# ========================================================

@order_bp.route("/api/demo/checkout", methods=["POST"])
def demo_checkout():
    """
    Simulates faculty presentation demo ordering:
    - Creates an isolated demo order with is_demo=True
    - Generates queue token with REC-DEMO-XXX prefix
    - Does NOT exhaust real physical stock inventory
    - Does NOT charge real payment
    - Clearly flagged for presentation purposes
    """
    s = db_session()
    user_id = session.get("user_id")

    from backend.models import User, Product, Canteen
    user = None
    if user_id:
        user = s.query(User).filter_by(id=user_id).first()

    # Fallback to demo student if not logged in
    if not user:
        user = s.query(User).filter_by(email="student@rajalakshmi.edu.in").first()
        if not user:
            user = s.query(User).first()

    data = request.get_json() or {}
    canteen_id = data.get("canteen_id")
    items_input = data.get("items", [])

    # If no items provided, use user's active cart or generate popular demo snacks
    if not items_input or not canteen_id:
        cart = s.query(Cart).filter_by(user_id=user.id).first()
        if cart and cart.items and len(cart.items) > 0:
            canteen_id = cart.canteen_id
            items_input = [{"product_id": ci.product_id, "quantity": ci.quantity} for ci in cart.items]
        else:
            # Default to Black Bug (Canteen 1) with popular snacks
            canteen_id = 1
            demo_prods = s.query(Product).filter_by(canteen_id=1, is_active=True).limit(2).all()
            items_input = [{"product_id": p.id, "quantity": 1} for p in demo_prods]

    try:
        order, queue_token, b64_qr = create_order(
            session=s,
            user=user,
            canteen_id=canteen_id,
            items_input=items_input,
            payment_method="FACULTY_DEMO",
            pickup_notes="Live Faculty Presentation Demo Order",
            is_demo=True
        )

        log_audit(
            action="DEMO_ORDER_PLACED",
            entity_type="ORDER",
            entity_id=order.id,
            details=f"Faculty Demo Order {order.order_number} created with token {queue_token.token_number}"
        )

        return jsonify({
            "success": True,
            "message": "Demo order placed successfully! Token generated for faculty presentation.",
            "is_demo": True,
            "order": order.to_dict(),
            "token": queue_token.token_number,
            "qr_code_b64": b64_qr
        }), 201

    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Demo checkout failed: {str(e)}"}), 500


@order_bp.route("/api/demo/advance-status/<int:order_id>", methods=["POST"])
def demo_advance_status(order_id):
    """
    Simulates progressive order status transition for faculty presentation:
    Placed -> Accepted -> Preparing -> Ready for Pickup -> Completed
    """
    s = db_session()
    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    # Modern 3-stage canteen counter lifecycle: Placed (Confirmed) -> Verified -> Collected
    lifecycle = ["Placed", "Verified", "Collected"]
    # Map legacy intermediate statuses to Placed or Verified
    status_map = {
        "Placed": 0, "Confirmed": 0, "Accepted": 1, "Preparing": 1, "Ready for Pickup": 1,
        "Verified": 1, "Collected": 2, "Completed": 2
    }
    current_idx = status_map.get(order.order_status, 0)
    next_idx = min(current_idx + 1, len(lifecycle) - 1)
    next_status = lifecycle[next_idx]

    order.order_status = next_status

    # Record history
    hist = OrderStatusHistory(
        order_id=order.id,
        status=next_status,
        changed_by=session.get("user_email", "faculty.presenter@rajalakshmi.edu.in"),
        comment=f"Faculty presentation lifecycle progression to '{next_status}'"
    )
    s.add(hist)
    s.commit()

    return jsonify({
        "success": True,
        "message": f"Order status advanced to {next_status}",
        "order_status": next_status,
        "order": order.to_dict()
    })


@order_bp.route("/api/demo/reset", methods=["POST"])
def demo_reset():
    """
    Resets all demo presentation data without deleting real users, orders, or inventory.
    """
    s = db_session()
    try:
        demo_orders = s.query(Order).filter(
            (Order.is_demo == True) | (Order.order_number.like("REC-DEMO%"))
        ).all()

        count = len(demo_orders)
        for ord_obj in demo_orders:
            s.delete(ord_obj)

        s.commit()

        log_audit(
            action="DEMO_RESET",
            entity_type="SYSTEM",
            entity_id=None,
            details=f"Demo presentation data reset. Removed {count} demo records."
        )

        return jsonify({
            "success": True,
            "message": f"Demo data reset cleanly. Removed {count} demo order(s). Real data was preserved.",
            "deleted_count": count
        })
    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Failed to reset demo: {str(e)}"}), 500

