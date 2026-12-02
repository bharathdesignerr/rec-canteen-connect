import unittest
import json
import datetime
import os
import sys

# Ensure root directory is on PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import app
from backend.database import db_session
from backend.models import User, Product, Canteen, Inventory, Order, OrderItem, Cart, CartItem, InventoryTransaction

class TestCartCheckoutReceiptWorkflow(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        self.s = db_session()

        # Find or create a verified test student
        student = self.s.query(User).filter_by(email="student@rajalakshmi.edu.in").first()
        if not student:
            student = self.s.query(User).filter(User.roles.any(name="student")).first()
        self.assertIsNotNone(student, "Test student must exist in database")
        self.student_id = student.id
        self.student_email = student.email
        self.student_name = student.full_name

        # Find Cheese Corn Sandwich and Blue Lagoon Mojito
        cheese_corn = self.s.query(Product).filter(Product.name.ilike("%Cheese Corn Sandwich%")).first()
        blue_lagoon = self.s.query(Product).filter(Product.name.ilike("%Blue Lagoon%")).first()
        self.assertIsNotNone(cheese_corn, "Cheese Corn Sandwich must exist in products")
        self.assertIsNotNone(blue_lagoon, "Blue Lagoon Mojito must exist in products")

        self.cheese_corn_id = cheese_corn.id
        self.cheese_corn_name = cheese_corn.name
        self.cheese_corn_price = float(cheese_corn.discount_price or cheese_corn.price)
        self.cheese_corn_canteen_id = cheese_corn.canteen_id

        self.blue_lagoon_id = blue_lagoon.id
        self.blue_lagoon_name = blue_lagoon.name
        self.blue_lagoon_price = float(blue_lagoon.discount_price or blue_lagoon.price)
        self.blue_lagoon_canteen_id = blue_lagoon.canteen_id

        # Ensure both products have initial stock
        for pid in (self.cheese_corn_id, self.blue_lagoon_id):
            inv = self.s.query(Inventory).filter_by(product_id=pid).first()
            if not inv:
                inv = Inventory(product_id=pid, quantity=50, low_stock_threshold=10)
                self.s.add(inv)
            elif inv.quantity < 10:
                inv.quantity = 50
                inv.is_sold_out = False
        self.s.commit()

        # Log in test student
        with self.client.session_transaction() as sess:
            sess["student_user_id"] = self.student_id
            sess["student_email"] = self.student_email
            sess["student_name"] = self.student_name
            sess["user_id"] = self.student_id
            sess["user_email"] = self.student_email
            sess["user_name"] = self.student_name

    def tearDown(self):
        self.s.rollback()

    def test_single_product_api(self):
        """1. Verify GET /api/products/<id> returns real product names, prices, and images."""
        res = self.client.get(f"/api/products/{self.cheese_corn_id}")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        p = data["product"]
        self.assertEqual(p["name"], self.cheese_corn_name)
        self.assertIn("cheese-corn-sandwich", p["image_url"])
        self.assertGreater(p["price"], 0)
        self.assertNotIn("Product #", p["name"])

    def test_complete_ordering_workflow_tests_a_to_h(self):
        """Execute full end-to-end Test Cases A through H as specified in prompt."""

        # -----------------------------------------------------------------
        # TEST CASE A: Add Cheese Corn Sandwich & Blue Lagoon. Verify names, images, prices.
        # -----------------------------------------------------------------
        canteen_id = self.cheese_corn_canteen_id
        sync_payload = {
            "canteen_id": canteen_id,
            "items": [
                {"product_id": self.cheese_corn_id, "quantity": 1},
                {"product_id": self.blue_lagoon_id, "quantity": 1}
            ]
        }
        res_sync = self.client.post("/api/cart/sync", json=sync_payload)
        self.assertEqual(res_sync.status_code, 200)
        cart_data = res_sync.get_json()["cart"]

        self.assertEqual(len(cart_data["items"]), 2)
        item_names = [i["name"] for i in cart_data["items"]]
        self.assertIn(self.cheese_corn_name, item_names)
        self.assertIn(self.blue_lagoon_name, item_names)
        for itm in cart_data["items"]:
            self.assertFalse(itm["name"].startswith("Product #"), "Must never show placeholder product name")
            self.assertIsNotNone(itm["image_url"])
            self.assertIn(".jpg", itm["image_url"])

        # -----------------------------------------------------------------
        # TEST CASE B: Increase Cheese Corn quantity to 2, remove Blue Lagoon.
        # Verify cart total updates correctly.
        # -----------------------------------------------------------------
        update_payload = {
            "canteen_id": canteen_id,
            "items": [
                {"product_id": self.cheese_corn_id, "quantity": 2}
            ]
        }
        res_update = self.client.post("/api/cart/sync", json=update_payload)
        self.assertEqual(res_update.status_code, 200)
        cart_after_update = res_update.get_json()["cart"]

        self.assertEqual(len(cart_after_update["items"]), 1)
        sandwich_item = cart_after_update["items"][0]
        self.assertEqual(sandwich_item["quantity"], 2)
        expected_subtotal = round(self.cheese_corn_price * 2, 2)
        self.assertEqual(cart_after_update["subtotal"], expected_subtotal)

        # -----------------------------------------------------------------
        # TEST CASE C: Refresh browser / load cart again. Verify persistence.
        # -----------------------------------------------------------------
        res_cart = self.client.get("/api/cart")
        self.assertEqual(res_cart.status_code, 200)
        persisted_cart = res_cart.get_json()["cart"]
        self.assertEqual(len(persisted_cart["items"]), 1)
        self.assertEqual(persisted_cart["items"][0]["product_id"], self.cheese_corn_id)
        self.assertEqual(persisted_cart["items"][0]["quantity"], 2)

        # -----------------------------------------------------------------
        # TEST CASE D: Proceed to checkout. Verify exact products, quantities & total.
        # -----------------------------------------------------------------
        checkout_items = [{"product_id": i["product_id"], "quantity": i["quantity"]} for i in persisted_cart["items"]]
        self.assertEqual(len(checkout_items), 1)
        self.assertEqual(checkout_items[0]["quantity"], 2)

        # Record initial stock before checkout
        self.s.expire_all()
        initial_inv = self.s.query(Inventory).filter_by(product_id=self.cheese_corn_id).first()
        initial_stock = initial_inv.quantity

        # -----------------------------------------------------------------
        # TEST CASE E: Confirm demo payment.
        # Verify successful order creation, stock deduction, and cart clearing.
        # -----------------------------------------------------------------
        checkout_payload = {
            "payment_method": "UPI_DEMO",
            "is_demo": True,
            "pickup_notes": "Please pack with extra napkins",
            "canteen_id": canteen_id,
            "items": checkout_items
        }
        res_checkout = self.client.post("/api/orders/checkout", json=checkout_payload)
        self.assertEqual(res_checkout.status_code, 201)
        order_resp = res_checkout.get_json()
        self.assertTrue(order_resp["success"])
        order_obj = order_resp["order"]
        order_id = order_obj["id"]

        # Verify stock was deducted by 2 units
        self.s.expire_all()
        post_inv = self.s.query(Inventory).filter_by(product_id=self.cheese_corn_id).first()
        self.assertEqual(post_inv.quantity, initial_stock - 2, "Stock must be deducted by ordered quantity")

        # Verify cart was cleared after successful order creation
        db_cart = self.s.query(Cart).filter_by(user_id=self.student_id).first()
        self.assertEqual(len(db_cart.items), 0, "Cart must be cleared after order is created")

        # -----------------------------------------------------------------
        # TEST CASE F: Open receipt for the order.
        # Verify all products, images, quantities, and amounts match checkout exactly.
        # -----------------------------------------------------------------
        res_receipt = self.client.get(f"/api/orders/{order_id}")
        self.assertEqual(res_receipt.status_code, 200)
        receipt_data = res_receipt.get_json()["order"]

        self.assertEqual(receipt_data["id"], order_id)
        self.assertEqual(receipt_data["order_number"], order_obj["order_number"])
        self.assertEqual(receipt_data["token"], order_resp["token"])
        self.assertEqual(receipt_data["total_amount"], expected_subtotal)
        self.assertEqual(len(receipt_data["items"]), 1)

        receipt_item = receipt_data["items"][0]
        self.assertEqual(receipt_item["product_id"], self.cheese_corn_id)
        self.assertEqual(receipt_item["product_name"], self.cheese_corn_name)
        self.assertEqual(receipt_item["quantity"], 2)
        self.assertEqual(receipt_item["subtotal"], expected_subtotal)
        self.assertIn("cheese-corn-sandwich", receipt_item["image_url"])
        self.assertEqual(receipt_data["payment_status"], "Demo Paid (Faculty Evaluation)")
        self.assertEqual(receipt_data["order_status"], "Placed")

        # -----------------------------------------------------------------
        # TEST CASE G: Try clicking Confirm Demo Payment twice with empty cart.
        # Verify duplicate orders are prevented.
        # -----------------------------------------------------------------
        empty_checkout_payload = {
            "payment_method": "UPI_DEMO",
            "is_demo": True,
            "pickup_notes": "Duplicate click test"
            # No items provided and DB cart is now empty
        }
        res_dup = self.client.post("/api/orders/checkout", json=empty_checkout_payload)
        self.assertEqual(res_dup.status_code, 400)
        dup_data = res_dup.get_json()
        self.assertFalse(dup_data["success"])
        self.assertIn("Cart is empty", dup_data["error"])

        # -----------------------------------------------------------------
        # TEST CASE H: Place another completely different order.
        # Verify previous order's items do not appear in the new receipt.
        # -----------------------------------------------------------------
        # Order 2: 1x Blue Lagoon Mojito
        new_order_payload = {
            "payment_method": "UPI_DEMO",
            "is_demo": True,
            "pickup_notes": "Second distinct order",
            "canteen_id": self.blue_lagoon_canteen_id,
            "items": [
                {"product_id": self.blue_lagoon_id, "quantity": 1}
            ]
        }
        res_new_order = self.client.post("/api/orders/checkout", json=new_order_payload)
        self.assertEqual(res_new_order.status_code, 201)
        new_order_id = res_new_order.get_json()["order"]["id"]
        self.assertNotEqual(new_order_id, order_id, "New order must receive distinct order ID")

        # Fetch new receipt
        res_new_receipt = self.client.get(f"/api/orders/{new_order_id}")
        self.assertEqual(res_new_receipt.status_code, 200)
        new_receipt_data = res_new_receipt.get_json()["order"]

        # Verify only Blue Lagoon is in the new receipt, NOT Cheese Corn Sandwich
        self.assertEqual(len(new_receipt_data["items"]), 1)
        self.assertEqual(new_receipt_data["items"][0]["product_id"], self.blue_lagoon_id)
        self.assertEqual(new_receipt_data["items"][0]["product_name"], self.blue_lagoon_name)
        new_item_names = [i["product_name"] for i in new_receipt_data["items"]]
        self.assertNotIn(self.cheese_corn_name, new_item_names, "Previous order's items must not appear in new receipt")

if __name__ == "__main__":
    unittest.main()
