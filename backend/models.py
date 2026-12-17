import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Numeric, Boolean,
    DateTime, ForeignKey, PrimaryKeyConstraint, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

DEFAULT_FOOD_IMAGE = "/images/food/default.jpg"


def normalize_image_url(raw_url, fallback=DEFAULT_FOOD_IMAGE):
    """Normalize relative/absolute image paths consistently across listings, cart, and orders."""
    if not raw_url:
        return fallback
    val = str(raw_url).strip().replace("\\", "/")
    if not val or val.lower() in ("none", "null", "undefined"):
        return fallback
    if val.startswith(("http://", "https://", "data:")):
        return val
    if val.startswith("./"):
        val = val[2:]
    if val.startswith("frontend/"):
        val = val[len("frontend/"):]
    elif val.startswith("/frontend/"):
        val = val[len("/frontend/"):]
    return val if val.startswith("/") else f"/{val}"

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(255))

    users = relationship("User", secondary="user_roles", back_populates="roles")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "description": self.description}


class UserRole(Base):
    __tablename__ = "user_roles"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    phone = Column(String(20))
    student_id = Column(String(50))
    department = Column(String(100))
    batch = Column(String(20))
    year = Column(String(50))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    roles = relationship("Role", secondary="user_roles", back_populates="users")
    cart = relationship("Cart", uselist=False, back_populates="user", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")

    def has_role(self, role_name):
        return any(r.name == role_name for r in self.roles)

    def to_dict(self, include_roles=True):
        data = {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "student_id": self.student_id,
            "department": self.department,
            "batch": self.batch,
            "year": self.year,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_roles:
            data["roles"] = [r.name for r in self.roles]
        return data


class Canteen(Base):
    __tablename__ = "canteens"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    slug = Column(String(120), unique=True, nullable=False)
    code = Column(String(10), unique=True, nullable=False)
    tagline = Column(String(255))
    description = Column(Text)
    location = Column(String(255), nullable=False)
    opening_time = Column(String(20), default="08:00 AM")
    closing_time = Column(String(20), default="05:30 PM")
    is_active = Column(Boolean, default=True)
    is_open = Column(Boolean, default=True, nullable=False)
    image_url = Column(String(255))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    products = relationship("Product", back_populates="canteen", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="canteen")

    def is_currently_open(self, now_dt=None):
        """Authoritative Admin-Controlled availability:
        Returns self.is_open (default True, toggled by admin in /admin/canteens).
        Operating hours (05:30 PM closing) remain purely informational display metadata."""
        if not self.is_active:
            return False
        val = getattr(self, "is_open", True)
        return bool(val if val is not None else True)

    def to_dict(self, include_product_count=False):
        open_status = self.is_currently_open()
        data = {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "code": self.code,
            "tagline": self.tagline,
            "description": self.description,
            "location": self.location,
            "opening_time": self.opening_time,
            "closing_time": self.closing_time,
            "is_active": self.is_active,
            "is_open": open_status,
            "status_text": "Open Now" if open_status else "Temporarily Closed",
            "next_opening": self.opening_time,
            "image_url": self.image_url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_product_count:
            data["product_count"] = len([p for p in self.products if p.is_active])
        return data


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    icon = Column(String(50))

    products = relationship("Product", back_populates="category")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "icon": self.icon
        }


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    canteen_id = Column(Integer, ForeignKey("canteens.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text)
    price = Column(Numeric(10, 2), nullable=False)
    discount_price = Column(Numeric(10, 2), nullable=True)
    is_veg = Column(Boolean, default=True)
    image_url = Column(String(255))
    prep_time_minutes = Column(Integer, default=10)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    canteen = relationship("Canteen", back_populates="products")
    category = relationship("Category", back_populates="products")
    inventory = relationship("Inventory", uselist=False, back_populates="product", cascade="all, delete-orphan")

    def to_dict(self, include_inventory=True):
        stock = 0
        is_sold_out = False
        low_stock = False
        if self.inventory:
            stock = self.inventory.quantity
            is_sold_out = self.inventory.is_sold_out or stock <= 0
            low_stock = stock <= self.inventory.low_stock_threshold

        effective_price = float(self.discount_price) if self.discount_price else float(self.price)

        data = {
            "id": self.id,
            "canteen_id": self.canteen_id,
            "canteen_name": self.canteen.name if self.canteen else None,
            "canteen_code": self.canteen.code if self.canteen else None,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "General",
            "name": self.name,
            "description": self.description,
            "price": float(self.price),
            "discount_price": float(self.discount_price) if self.discount_price else None,
            "effective_price": effective_price,
            "is_veg": self.is_veg,
            "image_url": normalize_image_url(self.image_url),
            "prep_time_minutes": self.prep_time_minutes,
            "is_active": self.is_active,
            "stock": stock,
            "is_sold_out": is_sold_out,
            "is_low_stock": low_stock,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        return data


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    quantity = Column(Integer, default=50, nullable=False)
    low_stock_threshold = Column(Integer, default=10, nullable=False)
    is_sold_out = Column(Boolean, default=False)
    last_restocked_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    product = relationship("Product", back_populates="inventory")

    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "product_name": self.product.name if self.product else None,
            "canteen_id": self.product.canteen_id if self.product else None,
            "canteen_name": self.product.canteen.name if self.product and self.product.canteen else None,
            "quantity": self.quantity,
            "low_stock_threshold": self.low_stock_threshold,
            "is_sold_out": self.is_sold_out or self.quantity <= 0,
            "last_restocked_at": self.last_restocked_at.isoformat() if self.last_restocked_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    change_amount = Column(Integer, nullable=False)
    reason = Column(String(100), nullable=False)
    reference_id = Column(String(100))
    created_by = Column(String(120))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "change_amount": self.change_amount,
            "reason": self.reason,
            "reference_id": self.reference_id,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Cart(Base):
    __tablename__ = "carts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    canteen_id = Column(Integer, ForeignKey("canteens.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="cart")
    canteen = relationship("Canteen")
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")

    def to_dict(self):
        items_data = [item.to_dict() for item in self.items]
        subtotal = sum(i["subtotal"] for i in items_data)
        total_items = sum(i["quantity"] for i in items_data)
        return {
            "id": self.id,
            "user_id": self.user_id,
            "canteen_id": self.canteen_id,
            "canteen_name": self.canteen.name if self.canteen else None,
            "canteen_code": self.canteen.code if self.canteen else None,
            "total_items": total_items,
            "subtotal": subtotal,
            "items": items_data,
        }


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True)
    cart_id = Column(Integer, ForeignKey("carts.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    __table_args__ = (UniqueConstraint("cart_id", "product_id", name="uq_cart_product"),)

    cart = relationship("Cart", back_populates="items")
    product = relationship("Product")

    def to_dict(self):
        price = float(self.product.discount_price if self.product and self.product.discount_price else (self.product.price if self.product else 0))
        return {
            "id": self.id,
            "product_id": self.product_id,
            "name": self.product.name if self.product else "Unknown",
            "price": price,
            "image_url": normalize_image_url(self.product.image_url if self.product else None),
            "canteen_id": self.product.canteen_id if self.product else None,
            "canteen_name": self.product.canteen.name if (self.product and self.product.canteen) else "Campus Outlet",
            "is_veg": self.product.is_veg if self.product else True,
            "quantity": self.quantity,
            "subtotal": round(price * self.quantity, 2),
            "stock": self.product.inventory.quantity if (self.product and self.product.inventory) else 0,
        }


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    order_number = Column(String(64), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    canteen_id = Column(Integer, ForeignKey("canteens.id", ondelete="RESTRICT"), nullable=False, index=True)
    subtotal = Column(Numeric(10, 2), nullable=False)
    tax_fee = Column(Numeric(10, 2), default=0.00)
    total_amount = Column(Numeric(10, 2), nullable=False)
    payment_status = Column(String(30), default="Pending", index=True)
    order_status = Column(String(30), default="Placed", index=True)
    payment_method = Column(String(50), default="PAY_AT_PICKUP")
    pickup_notes = Column(String(255))
    estimated_prep_minutes = Column(Integer, default=15)
    is_demo = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="orders")
    canteen = relationship("Canteen", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    queue_token = relationship("QueueToken", uselist=False, back_populates="order", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="order", cascade="all, delete-orphan")
    status_history = relationship("OrderStatusHistory", back_populates="order", cascade="all, delete-orphan")

    def to_dict(self):
        first_payment = self.payments[0] if self.payments else None
        return {
            "id": self.id,
            "order_number": self.order_number,
            "user_id": self.user_id,
            "student_name": self.user.full_name if self.user else "Student",
            "student_email": self.user.email if self.user else "",
            "student_id": self.user.student_id if self.user else "",
            "canteen_id": self.canteen_id,
            "canteen_name": self.canteen.name if self.canteen else "",
            "canteen_code": self.canteen.code if self.canteen else "",
            "subtotal": float(self.subtotal),
            "tax_fee": float(self.tax_fee or 0),
            "total_amount": float(self.total_amount),
            "payment_status": self.payment_status,
            "order_status": self.order_status,
            "payment_method": self.payment_method,
            "pickup_notes": self.pickup_notes,
            "estimated_prep_minutes": self.estimated_prep_minutes,
            "is_demo": bool(self.is_demo),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "token": self.queue_token.token_number if self.queue_token else None,
            "qr_data": self.queue_token.qr_data if self.queue_token else None,
            "qr_image_url": self.queue_token.qr_image_url if self.queue_token else None,
            "gateway_response": first_payment.gateway_response if first_payment else None,
            "payments": [p.to_dict() for p in self.payments],
            "items": [item.to_dict() for item in self.items],
            "item_count": sum(i.quantity for i in self.items),
        }


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    product_name = Column(String(150), nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)

    order = relationship("Order", back_populates="items")
    product = relationship("Product", foreign_keys=[product_id])

    def to_dict(self):
        img_url = normalize_image_url(self.product.image_url if self.product else None)
        return {
            "id": self.id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "image_url": img_url,
            "unit_price": float(self.unit_price),
            "quantity": self.quantity,
            "subtotal": float(self.subtotal),
        }


class QueueToken(Base):
    __tablename__ = "queue_tokens"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), unique=True, nullable=False)
    token_number = Column(String(30), unique=True, nullable=False, index=True)
    canteen_code = Column(String(10), nullable=False)
    sequence_number = Column(Integer, nullable=False)
    qr_data = Column(Text, nullable=False)
    qr_image_url = Column(String(255))
    is_called = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    order = relationship("Order", back_populates="queue_token")

    def to_dict(self):
        return {
            "id": self.id,
            "order_id": self.order_id,
            "token_number": self.token_number,
            "canteen_code": self.canteen_code,
            "sequence_number": self.sequence_number,
            "qr_data": self.qr_data,
            "qr_image_url": self.qr_image_url,
            "is_called": self.is_called,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    payment_reference = Column(String(100), unique=True, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    payment_method = Column(String(50), nullable=False)
    status = Column(String(30), default="Pending")
    gateway_response = Column(Text)
    verified_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    order = relationship("Order", back_populates="payments")

    def to_dict(self):
        return {
            "id": self.id,
            "order_id": self.order_id,
            "payment_reference": self.payment_reference,
            "amount": float(self.amount),
            "payment_method": self.payment_method,
            "status": self.status,
            "gateway_response": self.gateway_response,
            "verified_at": self.verified_at.isoformat() if self.verified_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(30), nullable=False)
    changed_by = Column(String(120))
    comment = Column(String(255))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    order = relationship("Order", back_populates="status_history")

    def to_dict(self):
        return {
            "id": self.id,
            "order_id": self.order_id,
            "status": self.status,
            "changed_by": self.changed_by,
            "comment": self.comment,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    user_email = Column(String(120))
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50))
    entity_id = Column(String(50))
    details = Column(Text)
    ip_address = Column(String(50))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_email": self.user_email,
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "details": self.details,
            "ip_address": self.ip_address,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
