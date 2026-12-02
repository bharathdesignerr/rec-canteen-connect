import datetime
from backend.models import Inventory, InventoryTransaction, Product

class InsufficientStockError(Exception):
    def __init__(self, product_name, available, requested):
        self.product_name = product_name
        self.available = available
        self.requested = requested
        super().__init__(f"Insufficient stock for '{product_name}'. Requested {requested}, but only {available} available.")

def reserve_stock(session, product_id, quantity, order_number):
    """
    Atomically checks and reserves stock for a product using row locking.
    Prevents overselling when simultaneous orders arrive.
    """
    # For PostgreSQL / SQLite: query and lock row
    inv = session.query(Inventory).filter(Inventory.product_id == product_id).with_for_update().first()
    if not inv:
        # If inventory record missing, create a default one
        product = session.query(Product).filter_by(id=product_id).first()
        prod_name = product.name if product else f"Product #{product_id}"
        inv = Inventory(product_id=product_id, quantity=30, low_stock_threshold=10)
        session.add(inv)
        session.flush()

    product = session.query(Product).filter_by(id=product_id).first()
    product_name = product.name if product else f"Product #{product_id}"

    if inv.quantity < quantity:
        raise InsufficientStockError(product_name, inv.quantity, quantity)

    inv.quantity -= quantity
    if inv.quantity <= 0:
        inv.is_sold_out = True
    inv.updated_at = datetime.datetime.utcnow()

    # Log inventory transaction
    txn = InventoryTransaction(
        product_id=product_id,
        change_amount=-quantity,
        reason="ORDER_RESERVATION",
        reference_id=str(order_number),
        created_by="system",
        created_at=datetime.datetime.utcnow()
    )
    session.add(txn)
    session.flush()

def restore_stock(session, product_id, quantity, order_number, reason="ORDER_CANCELLED"):
    """Restores reserved inventory when an order is cancelled or modified."""
    inv = session.query(Inventory).filter(Inventory.product_id == product_id).with_for_update().first()
    if inv:
        inv.quantity += quantity
        if inv.quantity > 0:
            inv.is_sold_out = False
        inv.updated_at = datetime.datetime.utcnow()

        txn = InventoryTransaction(
            product_id=product_id,
            change_amount=quantity,
            reason=reason,
            reference_id=str(order_number),
            created_by="system",
            created_at=datetime.datetime.utcnow()
        )
        session.add(txn)
        session.flush()

def restock_product(session, product_id, additional_quantity, admin_email):
    """Admin tool to replenish product stock."""
    inv = session.query(Inventory).filter(Inventory.product_id == product_id).with_for_update().first()
    if not inv:
        inv = Inventory(product_id=product_id, quantity=0, low_stock_threshold=10)
        session.add(inv)
        session.flush()

    inv.quantity += additional_quantity
    if inv.quantity > 0:
        inv.is_sold_out = False
    inv.last_restocked_at = datetime.datetime.utcnow()
    inv.updated_at = datetime.datetime.utcnow()

    txn = InventoryTransaction(
        product_id=product_id,
        change_amount=additional_quantity,
        reason="ADMIN_RESTOCK",
        reference_id=f"ADMIN:{admin_email}",
        created_by=admin_email,
        created_at=datetime.datetime.utcnow()
    )
    session.add(txn)
    session.flush()
    return inv
