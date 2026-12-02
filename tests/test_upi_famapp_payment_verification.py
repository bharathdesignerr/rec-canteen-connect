import os
import sys
import unittest

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from backend.app import app
from backend.database import db_session, Base, engine
from backend.models import User, Canteen, Product, Order, Payment, QueueToken, Inventory
from backend.config import Config

class TestUpiFamAppPaymentVerification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def setUp(self):
        self.s = db_session()

        # Ensure test student exists
        self.student = self.s.query(User).filter_by(email="test.student@rajalakshmi.edu.in").first()
        if not self.student:
            self.student = User(
                email="test.student@rajalakshmi.edu.in",
                student_id="2026CS101",
                full_name="Test Student",
                department="Computer Science and Engineering",
                is_admin=False
            )
            self.student.set_password("Student@123")
            self.s.add(self.student)
            self.s.commit()

        # Ensure admin exists
        self.admin = self.s.query(User).filter_by(email="bharath.s.2025.csd@rajalakshmi.edu.in").first()
        if not self.admin:
            self.admin = User(
                email="bharath.s.2025.csd@rajalakshmi.edu.in",
                student_id="251701009",
                full_name="Bharath S (Admin)",
                department="Computer Science and Design",
                is_admin=True
            )
            self.admin.set_password("251701009")
            self.s.add(self.admin)
            self.s.commit()

        # Ensure test canteen and product
        self.canteen = self.s.query(Canteen).filter_by(id=1).first()
        self.product = self.s.query(Product).filter_by(canteen_id=1, is_active=True).first()

    def tearDown(self):
        self.s.close()

    def login_student(self):
        self.client.post('/api/auth/logout?portal=all')
        res = self.client.post('/api/auth/login', json={
            "email": "test.student@rajalakshmi.edu.in",
            "password": "Password123",
            "portal": "student"
        })
        if res.status_code != 200:
            # Register if not exists
            self.client.post('/api/auth/register', json={
                "full_name": "Test Student",
                "email": "test.student@rajalakshmi.edu.in",
                "password": "Password123",
                "student_id": "251701999",
                "department": "Computer Science & Design (CSD)",
                "batch": "2025"
            })
            res = self.client.post('/api/auth/login', json={
                "email": "test.student@rajalakshmi.edu.in",
                "password": "Password123",
                "portal": "student"
            })
        self.assertEqual(res.status_code, 200)

    def login_admin(self):
        res = self.client.post('/api/auth/login', json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009",
            "admin_mode": True
        })
        self.assertEqual(res.status_code, 200)

    def test_01_static_famapp_qr_preview_and_asset_integrity(self):
        """Test preview QR endpoint serves Bharath's static FamApp QR details."""
        res = self.client.get('/api/orders/preview-qr?amount=120.00&canteen=Black%20Bug')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["payee_name"], "Bharath S")
        self.assertEqual(data["upi_id"], "9962836947@fam")
        self.assertIn("GPay, PhonePe, Paytm or FamApp", data["instructions"])
        self.assertEqual(data["qr_image_url"], "/images/payment/bharath_famapp_upi_qr.png")
        self.assertTrue(data.get("is_static", False))

        # Verify static asset file exists and is a clean standalone square QR image
        from PIL import Image
        img_path = os.path.join(Config.FRONTEND_DIR, "images", "payment", "bharath_famapp_upi_qr.png")
        self.assertTrue(os.path.exists(img_path), "FamApp static QR image must exist on disk")
        with Image.open(img_path) as im:
            self.assertEqual(im.size[0], im.size[1], "Extracted QR image must be square")
            self.assertGreaterEqual(im.size[0], 400, "Extracted QR image must be crisp and large enough to scan")

    def test_02_real_upi_checkout_succeeds_without_utr_and_is_pending(self):
        """Test real UPI checkout does not require UTR and stays Pending until admin verifies."""
        self.login_student()

        res = self.client.post('/api/orders/checkout', json={
            "payment_method": "UPI",
            "is_demo": False,
            "canteen_id": self.canteen.id,
            "items": [{"product_id": self.product.id, "quantity": 1}],
            "enforce_hours": False
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data.get("is_pending_verification"))
        self.assertIsNone(data.get("token"))
        self.assertNotIn("transaction_ref", data["order"])

        # Confirm submit-utr endpoint is completely removed
        order_id = data["order"]["id"]
        utr_res = self.client.post(f'/api/orders/{order_id}/submit-utr', json={"utr": "123456789012"})
        self.assertIn(utr_res.status_code, (404, 405))

    def test_03_real_upi_order_placed_as_pending_verification(self):
        """Test real UPI order creates Pending verification state without premature queue token."""
        self.login_student()

        res = self.client.post('/api/orders/checkout', json={
            "payment_method": "UPI",
            "is_demo": False,
            "canteen_id": self.canteen.id,
            "items": [{"product_id": self.product.id, "quantity": 1}],
            "enforce_hours": False
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data.get("is_pending_verification"))
        self.assertIsNone(data.get("token"), "Queue token must not be generated before admin verification")
        self.assertIsNone(data.get("qr_code_b64"), "Food QR must not be generated before admin verification")

        order = data["order"]
        self.assertEqual(order["payment_status"], "Pending")
        self.assertEqual(order["order_status"], "PENDING_VERIFICATION")
        self.assertFalse(order["is_demo"], "Must NOT be marked demo")
        self.assertIn("9962836947@fam", order["gateway_response"])

        # Check payment status endpoint
        status_res = self.client.get(f'/api/orders/{order["id"]}/payment-status')
        self.assertEqual(status_res.status_code, 200)
        sdata = status_res.get_json()
        self.assertTrue(sdata["is_pending"])
        self.assertFalse(sdata["is_paid"])
        self.assertFalse(sdata["is_rejected"])
        self.assertIsNone(sdata["token"])

    def test_04_admin_verification_approval_activates_queue_token(self):
        """Test admin verifying and approving payment generates Queue Token and marks Paid."""
        self.login_student()

        # Place pending order
        res = self.client.post('/api/orders/checkout', json={
            "payment_method": "UPI",
            "is_demo": False,
            "canteen_id": self.canteen.id,
            "items": [{"product_id": self.product.id, "quantity": 1}],
            "enforce_hours": False
        })
        self.assertEqual(res.status_code, 201)
        order_obj = res.get_json()["order"]
        order_id = order_obj["id"]
        order_number = order_obj["order_number"]

        # Log in as Admin
        self.login_admin()

        # Verify order appears in admin list with search by order number
        search_res = self.client.get(f'/api/admin/orders?search={order_number}')
        self.assertEqual(search_res.status_code, 200)
        s_orders = search_res.get_json()["orders"]
        self.assertTrue(any(o["id"] == order_id for o in s_orders))

        # Approve Payment
        verify_res = self.client.post(f'/api/admin/orders/{order_id}/verify-payment', json={
            "action": "approve",
            "notes": "Verified in FamApp transaction history"
        })
        self.assertEqual(verify_res.status_code, 200)
        vdata = verify_res.get_json()
        self.assertTrue(vdata["success"])
        v_order = vdata["order"]
        self.assertEqual(v_order["payment_status"], "Paid")
        self.assertEqual(v_order["order_status"], "Placed")
        self.assertIsNotNone(v_order["token"], "Queue token must now be generated upon verification")
        self.assertIsNotNone(v_order["qr_data"], "Food QR data must be present")

        # Student status polling should now confirm paid
        self.login_student()
        status_res = self.client.get(f'/api/orders/{order_id}/payment-status')
        self.assertEqual(status_res.status_code, 200)
        st_data = status_res.get_json()
        self.assertTrue(st_data["is_paid"])
        self.assertFalse(st_data["is_pending"])
        self.assertIsNotNone(st_data["token"])

    def test_05_admin_rejection_cancels_order_and_restores_inventory(self):
        """Test admin rejecting invalid UPI payment cancels order and restores inventory."""
        self.login_student()

        # Check current stock
        inv_before = self.s.query(Inventory).filter_by(product_id=self.product.id).first()
        stock_before = inv_before.quantity

        res = self.client.post('/api/orders/checkout', json={
            "payment_method": "UPI",
            "is_demo": False,
            "canteen_id": self.canteen.id,
            "items": [{"product_id": self.product.id, "quantity": 2}],
            "enforce_hours": False
        })
        self.assertEqual(res.status_code, 201)
        order_id = res.get_json()["order"]["id"]

        # Stock deducted by 2
        self.s.expire_all()
        inv_after = self.s.query(Inventory).filter_by(product_id=self.product.id).first()
        self.assertEqual(inv_after.quantity, stock_before - 2)

        # Admin rejects payment
        self.login_admin()
        reject_res = self.client.post(f'/api/admin/orders/{order_id}/verify-payment', json={
            "action": "reject",
            "notes": "Payment not received"
        })
        self.assertEqual(reject_res.status_code, 200)
        rdata = reject_res.get_json()
        self.assertTrue(rdata["success"])
        self.assertEqual(rdata["order"]["payment_status"], "Failed")
        self.assertEqual(rdata["order"]["order_status"], "Cancelled")

        # Inventory restored
        self.s.expire_all()
        inv_restored = self.s.query(Inventory).filter_by(product_id=self.product.id).first()
        self.assertEqual(inv_restored.quantity, stock_before)

    def test_06_strict_separation_of_demo_and_real_orders(self):
        """Test demo orders and real orders are strictly tagged and never mixed."""
        self.login_student()

        # 1. Place demo order
        demo_res = self.client.post('/api/orders/checkout', json={
            "payment_method": "UPI_DEMO",
            "is_demo": True,
            "canteen_id": self.canteen.id,
            "items": [{"product_id": self.product.id, "quantity": 1}],
            "enforce_hours": False
        })
        self.assertEqual(demo_res.status_code, 201)
        demo_order = demo_res.get_json()["order"]
        self.assertTrue(demo_order["is_demo"])
        self.assertIn("Demo Paid", demo_order["payment_status"])
        self.assertTrue(demo_order["order_number"].startswith("REC-DEMO-"))

        # 2. Place real UPI order
        real_res = self.client.post('/api/orders/checkout', json={
            "payment_method": "UPI",
            "is_demo": False,
            "canteen_id": self.canteen.id,
            "items": [{"product_id": self.product.id, "quantity": 1}],
            "enforce_hours": False
        })
        self.assertEqual(real_res.status_code, 201)
        real_order = real_res.get_json()["order"]
        self.assertFalse(real_order["is_demo"])
        self.assertEqual(real_order["payment_status"], "Pending")
        self.assertTrue(real_order["order_number"].startswith("REC-ORD-"))

if __name__ == '__main__':
    unittest.main()
