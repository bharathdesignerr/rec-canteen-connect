import os
import time
import qrcode
from io import BytesIO
import base64
import datetime
from sqlalchemy import func

from backend.config import Config
from backend.models import Order, QueueToken, Canteen


def generate_queue_token(session, order, canteen, is_demo=False):
    """
    Generates a unique canteen queue token such as REC-BB-012, REC-CS-008, REC-DOM-021.
    If is_demo is True, generates a marked faculty evaluation token (e.g. REC-DEMO-001).
    """
    canteen_code = (canteen.code or "REC").upper()

    # Count today's tokens for this canteen
    today_start = datetime.datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    count = session.query(func.count(QueueToken.id))\
        .filter(QueueToken.canteen_code == canteen_code, QueueToken.created_at >= today_start)\
        .scalar() or 0

    sequence_number = max((session.query(func.max(QueueToken.id)).scalar() or 0) + 1, count + 1)
    if is_demo:
        token_number = f"REC-DEMO-{sequence_number:03d}"
    else:
        token_number = f"REC-{canteen_code}-{sequence_number:03d}"

    while session.query(QueueToken).filter_by(token_number=token_number).first() is not None:
        sequence_number += 1
        if is_demo:
            token_number = f"REC-DEMO-{sequence_number:03d}"
        else:
            token_number = f"REC-{canteen_code}-{sequence_number:03d}"

    # Generate QR Payload (Safe, non-sensitive, verification metadata)
    timestamp = int(time.time())
    demo_tag = "|DEMO:TRUE" if is_demo else ""
    qr_payload = f"REC-TOKEN:{token_number}|ORD:{order.order_number}|CANTEEN:{canteen_code}|TIME:{timestamp}{demo_tag}"

    # Generate QR Code image
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=3,
    )
    qr.add_data(qr_payload)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#3E1B5B", back_color="white")  # Uses REC Brand Purple!

    # Save to file
    os.makedirs(Config.QR_FOLDER, exist_ok=True)
    filename = f"{token_number}.png"
    filepath = os.path.join(Config.QR_FOLDER, filename)
    img.save(filepath)

    qr_image_url = f"/images/qr/{filename}"

    # Also compute base64 data URI for instant rendering
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    b64_qr = f"data:image/png;base64,{base64.b64encode(buffered.getvalue()).decode()}"

    token_obj = QueueToken(
        order_id=order.id,
        token_number=token_number,
        canteen_code=canteen_code,
        sequence_number=sequence_number,
        qr_data=qr_payload,
        qr_image_url=qr_image_url,
        is_called=False
    )
    session.add(token_obj)
    session.flush()

    return token_obj, b64_qr


def calculate_queue_position(order, db_session):
    """
    Calculates the real-time queue position, orders ahead, and estimated waiting time
    for a given order based strictly on actual pending database records for that canteen.

    Consistent FIFO Rule:
    - Orders are queued by created_at ascending, id ascending.
    - Active pending statuses: 'Placed', 'Confirmed', 'Accepted', 'Preparing', 'Ready for Pickup', 'Verified'.
    - If no reliable queue info is available: returns 'Waiting time unavailable'.
    """
    if not order or not order.canteen_id:
        return {
            "queue_position": None,
            "orders_ahead": None,
            "estimated_wait_time": "Waiting time unavailable",
            "queue_message": "Waiting time unavailable",
            "queue_updated_at": datetime.datetime.now().strftime("%I:%M:%S %p")
        }

    now_str = datetime.datetime.now().strftime("%I:%M:%S %p")

    # 1. Terminal status: Collected / Completed
    if order.order_status in ("Collected", "Completed"):
        return {
            "queue_position": 0,
            "orders_ahead": 0,
            "estimated_wait_time": "Fulfilled",
            "queue_message": "Your food has been handed over. Enjoy your meal!",
            "is_collected": True,
            "queue_updated_at": now_str
        }

    # 2. Terminal status: Cancelled
    if order.order_status == "Cancelled":
        return {
            "queue_position": 0,
            "orders_ahead": 0,
            "estimated_wait_time": "Cancelled",
            "queue_message": "This order was cancelled.",
            "is_cancelled": True,
            "queue_updated_at": now_str
        }

    # 3. Counter-verified stage: Order QR has been scanned by counter staff
    if order.order_status == "Verified":
        return {
            "queue_position": 1,
            "orders_ahead": 0,
            "estimated_wait_time": "At Counter",
            "queue_message": "QR pass verified! Counter staff is handing over your meal.",
            "is_verified": True,
            "queue_updated_at": now_str
        }

    # 4. Pending / Confirmed stage (Placed, Accepted, Preparing, Ready for Pickup)
    active_statuses = ("Placed", "Confirmed", "Accepted", "Preparing", "Ready for Pickup", "Verified")

    # Count how many orders exist for the same canteen created before this order
    orders_ahead = db_session.query(Order).filter(
        Order.canteen_id == order.canteen_id,
        Order.order_status.in_(active_statuses),
        Order.id < order.id
    ).count()

    queue_pos = orders_ahead + 1

    if orders_ahead == 0:
        msg = "You are next! Present your QR pass at the canteen counter."
        est_time = "~1-2 mins"
    elif orders_ahead == 1:
        msg = "Your turn is approaching! 1 order ahead of you."
        est_time = "~2-3 mins"
    else:
        canteen_name = order.canteen.name if order.canteen else "this counter"
        msg = f"{orders_ahead} orders ahead of you at {canteen_name}."
        est_time = f"~{max(3, orders_ahead * 2)} mins"

    return {
        "queue_position": queue_pos,
        "orders_ahead": orders_ahead,
        "estimated_wait_time": est_time,
        "queue_message": msg,
        "is_verified": False,
        "queue_updated_at": now_str
    }
