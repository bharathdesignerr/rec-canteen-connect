import os
import sys
import unittest

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from backend.app import app
from backend.database import init_db, db_session
from backend.models import User, Order, QueueToken, Cart
from backend.config import Config

class TestSessionIsolation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()
        init_db()

    def setUp(self):
        self.session = db_session()

    def tearDown(self):
        db_session.remove()

    def test_01_student_login_and_order_placement(self):
        """Scenario 1 & 2: Student logs in, checks profile, and places order."""
        print("\n--- Test 1: Student Login and Order Placement ---")
        student_email = "student@rajalakshmi.edu.in"
        res = self.client.post('/api/auth/login', json={
            "email": student_email,
            "password": "student123",
            "admin_mode": False
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["portal"], "student")
        student_id = data["user"]["id"]
        student_name = data["user"]["full_name"]

        # Student portal checks /api/auth/me?portal=student
        me_stu = self.client.get('/api/auth/me?portal=student')
        self.assertEqual(me_stu.status_code, 200)
        me_stu_data = me_stu.get_json()
        self.assertTrue(me_stu_data["authenticated"])
        self.assertEqual(me_stu_data["user"]["id"], student_id)
        self.assertEqual(me_stu_data["user"]["email"], student_email)

        # Place an order
        self.client.post('/api/cart/add', json={"product_id": 1, "quantity": 1, "force_switch": True})
        order_res = self.client.post('/api/orders/checkout', json={"payment_method": "DEMO_UPI"})
        self.assertEqual(order_res.status_code, 201)
        order_data = order_res.get_json()
        created_order_id = order_data["order"]["id"]

        # Verify order belongs to student in DB
        s = db_session()
        db_order = s.query(Order).filter_by(id=created_order_id).first()
        self.assertIsNotNone(db_order)
        self.assertEqual(db_order.user_id, student_id)
        print(f"SUCCESS: Student {student_name} (ID: {student_id}) placed Order #{db_order.order_number}")

    def test_02_admin_login_without_overwriting_student(self):
        """Scenario 3 & 4: Admin Abdul Raheem logs in in the same browser. Both identities must coexist."""
        print("\n--- Test 2: Concurrent Student and Admin Login (Same Browser Client) ---")
        # 1. Login Student Bharat
        stu_login = self.client.post('/api/auth/login', json={
            "email": "student@rajalakshmi.edu.in",
            "password": "student123",
            "admin_mode": False
        })
        self.assertEqual(stu_login.status_code, 200)
        stu_id = stu_login.get_json()["user"]["id"]
        stu_name = stu_login.get_json()["user"]["full_name"]

        # 2. Login Admin Abdul Raheem in the SAME client session
        admin_email = "abdulrahim.u.2025.csd@rajalakshmi.edu.in"
        adm_login = self.client.post('/api/auth/login', json={
            "email": admin_email,
            "password": "251701001",
            "admin_mode": True
        })
        self.assertEqual(adm_login.status_code, 200)
        adm_data = adm_login.get_json()
        self.assertTrue(adm_data["is_admin"])
        adm_id = adm_data["user"]["id"]
        adm_name = adm_data["user"]["full_name"]
        self.assertNotEqual(stu_id, adm_id)

        # 3. CRITICAL CHECK: Student Portal still identifies Student!
        stu_me = self.client.get('/api/auth/me?portal=student')
        self.assertEqual(stu_me.status_code, 200)
        stu_me_data = stu_me.get_json()
        self.assertTrue(stu_me_data["authenticated"])
        self.assertEqual(stu_me_data["user"]["id"], stu_id, "Student ID must NOT change to Admin ID!")
        self.assertEqual(stu_me_data["user"]["full_name"], stu_name)
        self.assertTrue(stu_me_data["has_admin_session"])

        # 4. CRITICAL CHECK: Admin Portal identifies Admin Abdul Raheem!
        adm_me = self.client.get('/api/auth/me?portal=admin')
        self.assertEqual(adm_me.status_code, 200)
        adm_me_data = adm_me.get_json()
        self.assertTrue(adm_me_data["authenticated"])
        self.assertEqual(adm_me_data["user"]["id"], adm_id)
        self.assertEqual(adm_me_data["user"]["email"], admin_email)
        self.assertTrue(adm_me_data["is_admin"])

        print(f"SUCCESS: Student Portal identifies '{stu_name}' AND Admin Portal identifies '{adm_name}' concurrently!")

    def test_03_refresh_preserves_identities(self):
        """Scenario 5: Multiple sequential page requests/refreshes maintain separated identities."""
        print("\n--- Test 3: Multiple Refreshes Maintain Dual Session State ---")
        # Ensure dual session is set
        self.client.post('/api/auth/login', json={"email": "student@rajalakshmi.edu.in", "password": "student123", "admin_mode": False})
        self.client.post('/api/auth/login', json={"email": "bharath.s.2025.csd@rajalakshmi.edu.in", "password": "251701009", "admin_mode": True})

        # Multiple simulated refreshes
        for i in range(3):
            s_res = self.client.get('/api/auth/me?portal=student')
            self.assertEqual(s_res.get_json()["user"]["email"], "student@rajalakshmi.edu.in")

            a_res = self.client.get('/api/auth/me?portal=admin')
            self.assertEqual(a_res.get_json()["user"]["email"], "bharath.s.2025.csd@rajalakshmi.edu.in")

        print("SUCCESS: 3 sequential refreshes verified complete identity stability.")

    def test_04_logout_admin_preserves_student_session(self):
        """Scenario 6: Logging out of Admin Portal does NOT log student out."""
        print("\n--- Test 4: Admin Logout Isolation ---")
        # Login both
        self.client.post('/api/auth/login', json={"email": "student@rajalakshmi.edu.in", "password": "student123", "admin_mode": False})
        self.client.post('/api/auth/login', json={"email": "abdulrahim.u.2025.csd@rajalakshmi.edu.in", "password": "251701001", "admin_mode": True})

        # Logout Admin
        logout_res = self.client.post('/api/auth/logout?portal=admin')
        self.assertEqual(logout_res.status_code, 200)

        # Admin must be logged out
        adm_check = self.client.get('/api/auth/me?portal=admin')
        self.assertFalse(adm_check.get_json()["authenticated"])

        # Student MUST REMAIN LOGGED IN
        stu_check = self.client.get('/api/auth/me?portal=student')
        self.assertTrue(stu_check.get_json()["authenticated"])
        self.assertEqual(stu_check.get_json()["user"]["email"], "student@rajalakshmi.edu.in")
        print("SUCCESS: Admin logged out while Student session remains 100% active!")

    def test_05_logout_student_preserves_admin_session(self):
        """Scenario 7: Logging out of Student Portal does NOT log admin out."""
        print("\n--- Test 5: Student Logout Isolation ---")
        # Login both
        self.client.post('/api/auth/login', json={"email": "student@rajalakshmi.edu.in", "password": "student123", "admin_mode": False})
        self.client.post('/api/auth/login', json={"email": "abdulrahim.u.2025.csd@rajalakshmi.edu.in", "password": "251701001", "admin_mode": True})

        # Logout Student
        logout_res = self.client.post('/api/auth/logout?portal=student')
        self.assertEqual(logout_res.status_code, 200)

        # Student must be logged out
        stu_check = self.client.get('/api/auth/me?portal=student')
        self.assertFalse(stu_check.get_json()["authenticated"])

        # Admin MUST REMAIN LOGGED IN
        adm_check = self.client.get('/api/auth/me?portal=admin')
        self.assertTrue(adm_check.get_json()["authenticated"])
        self.assertEqual(adm_check.get_json()["user"]["email"], "abdulrahim.u.2025.csd@rajalakshmi.edu.in")
        print("SUCCESS: Student logged out while Admin session remains 100% active!")

    def test_06_protected_routes_unauthenticated_rejection(self):
        """Scenario 8: Unauthenticated access rejection for student and admin routes."""
        print("\n--- Test 6: Strict RBAC Protection on API Endpoints ---")
        # Ensure fresh client with no cookies
        fresh_client = app.test_client()

        # Unauthenticated student route
        cart_res = fresh_client.get('/api/cart')
        self.assertEqual(cart_res.status_code, 401)
        self.assertIn("Authentication required", cart_res.get_json()["error"])

        # Unauthenticated admin route
        dash_res = fresh_client.get('/api/admin/dashboard')
        self.assertEqual(dash_res.status_code, 401)
        self.assertIn("Admin authentication required", dash_res.get_json()["error"])

        # Student attempting to access admin route -> 403 Forbidden
        fresh_client.post('/api/auth/login', json={"email": "student@rajalakshmi.edu.in", "password": "student123"})
        forbidden_admin = fresh_client.get('/api/admin/dashboard')
        self.assertEqual(forbidden_admin.status_code, 403)

        print("SUCCESS: Unauthenticated and unauthorized access strictly rejected with 401/403.")

    def test_07_order_ownership_integrity(self):
        """Scenario 9: Confirm orders placed by student belong to student even if admin is active."""
        print("\n--- Test 7: Order Ownership Integrity ---")
        # Student logs in and adds item
        self.client.post('/api/auth/login', json={"email": "student@rajalakshmi.edu.in", "password": "student123"})
        # Admin Abdul Raheem also logs in
        self.client.post('/api/auth/login', json={"email": "abdulrahim.u.2025.csd@rajalakshmi.edu.in", "password": "251701001", "admin_mode": True})

        # Student checkout
        stu_res = self.client.post('/api/auth/login', json={"email": "student@rajalakshmi.edu.in", "password": "student123"})
        expected_student_name = stu_res.get_json()["user"]["full_name"]

        self.client.post('/api/cart/add', json={"product_id": 2, "quantity": 1, "force_switch": True})
        order_res = self.client.post('/api/orders/checkout', json={"payment_method": "DEMO_UPI"})
        self.assertEqual(order_res.status_code, 201)
        order_id = order_res.get_json()["order"]["id"]

        # Fetch detail as student
        detail_res = self.client.get(f'/api/orders/{order_id}')
        self.assertEqual(detail_res.status_code, 200)
        self.assertEqual(detail_res.get_json()["order"]["student_name"], expected_student_name)
        self.assertNotIn("Abdul", detail_res.get_json()["order"]["student_name"])
        print(f"SUCCESS: Order ownership strictly preserved for student '{expected_student_name}' under active admin session!")

if __name__ == '__main__':
    unittest.main()
