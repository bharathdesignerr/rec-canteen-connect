from flask import Blueprint, request, jsonify, session
from backend.database import db_session
from backend.models import Canteen, Category, Product, Cart, CartItem, Inventory, User
from backend.auth import login_required, get_current_student_id

student_bp = Blueprint("student_bp", __name__)

@student_bp.route("/api/canteens", methods=["GET"])
def get_canteens():
    s = db_session()
    canteens = s.query(Canteen).filter_by(is_active=True).order_by(Canteen.id.asc()).all()
    canteen_list = []
    for c in canteens:
        cd = c.to_dict(include_product_count=True)
        cd["menu_items"] = [p.name for p in c.products if p.is_active]
        cd["categories"] = list(set([p.category.name for p in c.products if p.category and p.is_active]))
        canteen_list.append(cd)
    return jsonify({
        "success": True,
        "count": len(canteen_list),
        "canteens": canteen_list
    })


@student_bp.route("/api/canteens/<int:canteen_id>", methods=["GET"])
def get_canteen_detail(canteen_id):
    s = db_session()
    canteen = s.query(Canteen).filter_by(id=canteen_id, is_active=True).first()
    if not canteen:
        return jsonify({"success": False, "error": "Canteen not found"}), 404

    products = s.query(Product).filter_by(canteen_id=canteen_id, is_active=True).all()
    
    # Group products by category
    categories_dict = {}
    for p in products:
        cat_name = p.category.name if p.category else "Other Snacks"
        if cat_name not in categories_dict:
            categories_dict[cat_name] = {
                "category_id": p.category_id,
                "category_name": cat_name,
                "icon": p.category.icon if p.category else "🍽️",
                "products": []
            }
        categories_dict[cat_name]["products"].append(p.to_dict())

    return jsonify({
        "success": True,
        "canteen": canteen.to_dict(),
        "menu": list(categories_dict.values()),
        "total_products": len(products)
    })


@student_bp.route("/api/categories", methods=["GET"])
def get_categories():
    s = db_session()
    cats = s.query(Category).order_by(Category.id.asc()).all()
    return jsonify({
        "success": True,
        "categories": [c.to_dict() for c in cats]
    })


@student_bp.route("/api/products", methods=["GET"])
def get_products():
    s = db_session()
    q = s.query(Product).filter_by(is_active=True)

    canteen_id = request.args.get("canteen_id")
    category_id = request.args.get("category_id")
    search_query = request.args.get("q", "").strip()
    veg_only = request.args.get("veg")

    if canteen_id:
        q = q.filter(Product.canteen_id == int(canteen_id))
    if category_id:
        q = q.filter(Product.category_id == int(category_id))
    if search_query:
        q = q.filter(Product.name.ilike(f"%{search_query}%"))
    if veg_only and veg_only.lower() in ("true", "1"):
        q = q.filter(Product.is_veg == True)

    products = q.order_by(Product.id.asc()).all()
    return jsonify({
        "success": True,
        "count": len(products),
        "products": [p.to_dict() for p in products]
    })


@student_bp.route("/api/products/<int:product_id>", methods=["GET"])
def get_product_detail(product_id):
    s = db_session()
    product = s.query(Product).filter_by(id=product_id, is_active=True).first()
    if not product:
        return jsonify({"success": False, "error": f"Product #{product_id} not found or inactive"}), 404
    return jsonify({
        "success": True,
        "product": product.to_dict()
    })


@student_bp.route("/api/products/featured", methods=["GET"])
def get_featured_products():
    s = db_session()
    # Curated picks across Black Bug, Cafe Seva, Domino's, Fresh Juice, and Hotspot
    featured_ids = [1, 2, 8, 12, 17, 26, 31, 33, 43, 49, 54, 56, 59, 61, 65, 68]
    products = s.query(Product).filter(Product.id.in_(featured_ids), Product.is_active == True).all()
    return jsonify({
        "success": True,
        "products": [p.to_dict() for p in products]
    })


# ------------------- CART APIS -------------------

def _get_or_create_cart(session_db, user_id):
    cart = session_db.query(Cart).filter_by(user_id=user_id).first()
    if not cart:
        cart = Cart(user_id=user_id)
        session_db.add(cart)
        session_db.flush()
    return cart


@student_bp.route("/api/cart", methods=["GET"])
@login_required
def get_cart():
    user_id = get_current_student_id()
    s = db_session()
    cart = _get_or_create_cart(s, user_id)
    return jsonify({
        "success": True,
        "cart": cart.to_dict()
    })


@student_bp.route("/api/cart/add", methods=["POST"])
@login_required
def add_to_cart():
    data = request.get_json() or {}
    product_id = data.get("product_id")
    quantity = int(data.get("quantity", 1))
    force_switch = data.get("force_switch", False)

    if not product_id or quantity <= 0:
        return jsonify({"success": False, "error": "Invalid product or quantity"}), 400

    s = db_session()
    user_id = get_current_student_id()
    cart = _get_or_create_cart(s, user_id)

    product = s.query(Product).filter_by(id=product_id, is_active=True).first()
    if not product:
        return jsonify({"success": False, "error": "Product not found or inactive"}), 404

    # Check inventory
    stock = product.inventory.quantity if product.inventory else 0
    if stock < quantity or (product.inventory and product.inventory.is_sold_out):
        return jsonify({
            "success": False,
            "error": f"Sorry, '{product.name}' is out of stock or does not have enough quantity."
        }), 400

    # Check single-canteen rule
    if cart.canteen_id and cart.canteen_id != product.canteen_id and len(cart.items) > 0:
        if not force_switch:
            existing_canteen = s.query(Canteen).filter_by(id=cart.canteen_id).first()
            return jsonify({
                "success": False,
                "different_canteen": True,
                "current_canteen": existing_canteen.name if existing_canteen else "Another canteen",
                "new_canteen": product.canteen.name if product.canteen else "New canteen",
                "error": f"Your cart currently contains items from {existing_canteen.name if existing_canteen else 'another canteen'}. Would you like to clear your cart and start an order from {product.canteen.name}?"
            }), 409
        else:
            # Clear old canteen items
            s.query(CartItem).filter_by(cart_id=cart.id).delete()
            cart.canteen_id = product.canteen_id

    # If cart had no canteen set yet
    if not cart.canteen_id:
        cart.canteen_id = product.canteen_id

    # Check if item is already in cart
    cart_item = s.query(CartItem).filter_by(cart_id=cart.id, product_id=product_id).first()
    if cart_item:
        new_qty = cart_item.quantity + quantity
        if new_qty > stock:
            return jsonify({
                "success": False,
                "error": f"Cannot add {quantity} more. Only {stock} in stock (you already have {cart_item.quantity} in cart)."
            }), 400
        cart_item.quantity = new_qty
    else:
        cart_item = CartItem(cart_id=cart.id, product_id=product_id, quantity=quantity)
        s.add(cart_item)

    s.commit()
    return jsonify({
        "success": True,
        "message": f"Added {product.name} to cart!",
        "cart": cart.to_dict()
    })


@student_bp.route("/api/cart/update", methods=["POST"])
@login_required
def update_cart_item():
    data = request.get_json() or {}
    cart_item_id = data.get("cart_item_id")
    product_id = data.get("product_id")
    quantity = int(data.get("quantity", 1))

    user_id = get_current_student_id()
    s = db_session()
    cart = _get_or_create_cart(s, user_id)

    q = s.query(CartItem).filter(CartItem.cart_id == cart.id)
    item = None
    if cart_item_id:
        item = q.filter(CartItem.id == cart_item_id).first()
    if not item and product_id:
        item = q.filter(CartItem.product_id == product_id).first()
    if not item and not cart_item_id and not product_id:
        return jsonify({"success": False, "error": "Item identifier missing"}), 400

    if not item:
        return jsonify({"success": False, "error": "Item not found in cart"}), 404

    if quantity <= 0:
        s.delete(item)
    else:
        # Check stock limit
        stock = item.product.inventory.quantity if (item.product and item.product.inventory) else 0
        if quantity > stock:
            return jsonify({
                "success": False,
                "error": f"Only {stock} available in stock for {item.product.name}."
            }), 400
        item.quantity = quantity

    s.flush()
    # If cart is now empty, reset canteen_id
    if len(cart.items) == 0:
        cart.canteen_id = None

    s.commit()
    return jsonify({
        "success": True,
        "message": "Cart updated",
        "cart": cart.to_dict()
    })


@student_bp.route("/api/cart/remove", methods=["POST"])
@login_required
def remove_cart_item():
    data = request.get_json() or {}
    product_id = data.get("product_id")
    cart_item_id = data.get("cart_item_id")

    user_id = get_current_student_id()
    s = db_session()
    cart = _get_or_create_cart(s, user_id)

    q = s.query(CartItem).filter(CartItem.cart_id == cart.id)
    item = None
    if cart_item_id:
        item = q.filter(CartItem.id == cart_item_id).first()
    if not item and product_id:
        item = q.filter(CartItem.product_id == product_id).first()
    if not cart_item_id and not product_id:
        return jsonify({"success": False, "error": "Missing item identifier"}), 400

    if item:
        s.delete(item)
        s.flush()
        if len(cart.items) == 0:
            cart.canteen_id = None
        s.commit()

    return jsonify({
        "success": True,
        "message": "Item removed from cart",
        "cart": cart.to_dict()
    })


@student_bp.route("/api/cart/clear", methods=["POST"])
@login_required
def clear_cart():
    user_id = get_current_student_id()
    s = db_session()
    cart = _get_or_create_cart(s, user_id)
    s.query(CartItem).filter_by(cart_id=cart.id).delete()
    cart.canteen_id = None
    s.commit()
    return jsonify({
        "success": True,
        "message": "Cart cleared",
        "cart": cart.to_dict()
    })


@student_bp.route("/api/cart/sync", methods=["POST"])
@login_required
def sync_cart():
    """
    Atomically synchronizes the full cart payload into the database for the active student.
    Accepts: { items: [ { product_id, quantity }, ... ], canteen_id: int }
    """
    user_id = get_current_student_id()
    s = db_session()
    cart = _get_or_create_cart(s, user_id)
    data = request.get_json() or {}
    items_input = data.get("items", [])
    canteen_id = data.get("canteen_id")

    s.query(CartItem).filter_by(cart_id=cart.id).delete()

    resolved_canteen_id = canteen_id
    for itm in items_input:
        pid = itm.get("product_id") or itm.get("id")
        qty = int(itm.get("quantity", 1))
        if not pid or qty <= 0:
            continue
        prod = s.query(Product).filter_by(id=pid, is_active=True).first()
        if prod:
            if not resolved_canteen_id:
                resolved_canteen_id = prod.canteen_id
            ci = CartItem(cart_id=cart.id, product_id=prod.id, quantity=qty)
            s.add(ci)

    cart.canteen_id = resolved_canteen_id
    s.commit()
    return jsonify({
        "success": True,
        "message": "Cart synced successfully",
        "cart": cart.to_dict()
    })


# ------------------- PROFILE APIS -------------------

@student_bp.route("/api/profile", methods=["GET", "PUT"])
@login_required
def handle_profile():
    user_id = get_current_student_id()
    s = db_session()
    user = s.query(User).filter_by(id=user_id).first()
    if not user:
        return jsonify({"success": False, "error": "User not found"}), 404

    if request.method == "GET":
        return jsonify({
            "success": True,
            "profile": user.to_dict()
        })

    data = request.get_json() or {}
    user.full_name = data.get("full_name", user.full_name).strip()
    user.phone = data.get("phone", user.phone).strip()
    user.student_id = data.get("student_id", user.student_id).strip()
    user.department = data.get("department", user.department).strip()
    user.year = data.get("year", user.year).strip()

    s.commit()
    return jsonify({
        "success": True,
        "message": "Profile updated successfully.",
        "profile": user.to_dict()
    })
