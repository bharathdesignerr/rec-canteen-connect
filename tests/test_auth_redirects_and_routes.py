import unittest
import os
import sys

# Ensure root directory is on PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import app
from backend.database import db_session, init_db
from backend.models import User


class TestAuthRedirectsAndRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()
        init_db()

    def setUp(self):
        # Create fresh client before each test
        self.client = app.test_client()

    def test_01_student_routes_accessible_and_never_redirect_to_admin(self):
        """Student routes (/, /login, /orders, /canteens) must always serve student HTML and never redirect to /admin."""
        # Unauthenticated access
        res_home = self.client.get("/")
        self.assertEqual(res_home.status_code, 200)
        self.assertIn(b"REC Canteen Connect", res_home.data)
        self.assertNotIn(b"ADMIN CONSOLE", res_home.data)

        res_login = self.client.get("/login")
        self.assertEqual(res_login.status_code, 200)
        self.assertIn(b"Student Sign In", res_login.data)

        res_orders = self.client.get("/orders")
        self.assertEqual(res_orders.status_code, 200)
        self.assertIn(b"Track Orders", res_orders.data)

    def test_02_admin_routes_protected_server_side(self):
        """Admin routes (/admin, /admin/dashboard, /admin/scanner, /admin/orders) must redirect unauthenticated visitors to /admin/login."""
        # Unauthenticated visits to admin dashboard
        res_admin = self.client.get("/admin")
        self.assertEqual(res_admin.status_code, 302)
        self.assertIn("/admin/login", res_admin.location)

        res_dash = self.client.get("/admin/dashboard")
        self.assertEqual(res_dash.status_code, 302)
        self.assertIn("/admin/login", res_dash.location)

        res_scanner = self.client.get("/admin/scanner")
        self.assertEqual(res_scanner.status_code, 302)
        self.assertIn("/admin/login", res_scanner.location)

        res_admin_orders = self.client.get("/admin/orders")
        self.assertEqual(res_admin_orders.status_code, 302)
        self.assertIn("/admin/login", res_admin_orders.location)

        # Admin login page itself is publicly accessible
        res_admin_login = self.client.get("/admin/login")
        self.assertEqual(res_admin_login.status_code, 200)
        self.assertIn(b"Canteen Administration", res_admin_login.data)

    def test_03_login_redirect_targets(self):
        """Student login redirects to '/', Admin login redirects to '/admin'."""
        # 1. Student Login
        stu_res = self.client.post("/api/auth/login", json={
            "email": "student@rajalakshmi.edu.in",
            "password": "student123",
            "admin_mode": False
        })
        self.assertEqual(stu_res.status_code, 200)
        stu_data = stu_res.get_json()
        self.assertTrue(stu_data["success"])
        self.assertEqual(stu_data["redirect_url"], "/")
        self.assertFalse(stu_data["is_admin"])
        self.assertEqual(stu_data["portal"], "student")

        # 2. Admin Login
        adm_res = self.client.post("/api/auth/login", json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009",
            "admin_mode": True
        })
        self.assertEqual(adm_res.status_code, 200)
        adm_data = adm_res.get_json()
        self.assertTrue(adm_data["success"])
        self.assertEqual(adm_data["redirect_url"], "/admin")
        self.assertTrue(adm_data["is_admin"])
        self.assertEqual(adm_data["portal"], "admin")

    def test_04_admin_login_does_not_redirect_or_display_admin_on_student_pages(self):
        """CRITICAL: When logged in as Admin, student homepage '/' still displays student website and never redirects to /admin."""
        # Log in Admin
        adm_res = self.client.post("/api/auth/login", json={
            "email": "abdulrahim.u.2025.csd@rajalakshmi.edu.in",
            "password": "251701001",
            "admin_mode": True
        })
        self.assertEqual(adm_res.status_code, 200)

        # 1. Admin route works and returns admin dashboard
        res_admin = self.client.get("/admin")
        self.assertEqual(res_admin.status_code, 200)
        self.assertIn(b"Admin Dashboard", res_admin.data)
        self.assertIn(b"REC CANTEEN", res_admin.data)

        # 2. Student Homepage '/' MUST NOT redirect to /admin!
        res_home = self.client.get("/")
        self.assertEqual(res_home.status_code, 200)
        self.assertIn(b"REC Canteen Connect", res_home.data)
        self.assertIn(b"Skip the Queue", res_home.data)

        # 3. Student Orders page MUST NOT redirect to /admin!
        res_orders = self.client.get("/orders")
        self.assertEqual(res_orders.status_code, 200)

        # 4. Student API check reports student portal is NOT admin
        res_me_stu = self.client.get("/api/auth/me?portal=student")
        self.assertEqual(res_me_stu.status_code, 200)
        self.assertFalse(res_me_stu.get_json()["is_admin"])

        # 5. Admin API check reports admin is active
        res_me_adm = self.client.get("/api/auth/me?portal=admin")
        self.assertEqual(res_me_adm.status_code, 200)
        self.assertTrue(res_me_adm.get_json()["authenticated"])
        self.assertTrue(res_me_adm.get_json()["is_admin"])

    def test_05_logged_in_student_cannot_access_admin_portal(self):
        """A logged-in student has zero access to admin routes or APIs."""
        # Log in purely as student
        stu_res = self.client.post("/api/auth/login", json={
            "email": "student@rajalakshmi.edu.in",
            "password": "student123",
            "admin_mode": False
        })
        self.assertEqual(stu_res.status_code, 200)

        # Visiting /admin redirects student to /admin/login
        res_admin = self.client.get("/admin")
        self.assertEqual(res_admin.status_code, 302)
        self.assertIn("/admin/login", res_admin.location)

        # Calling admin API returns 403 Forbidden
        res_api = self.client.get("/api/admin/dashboard")
        self.assertEqual(res_api.status_code, 403)


if __name__ == "__main__":
    unittest.main()
