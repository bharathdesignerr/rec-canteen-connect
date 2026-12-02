import unittest
import json
import os
import sys

# Ensure root directory is on PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import app
from backend.database import db_session, init_db
from backend.models import User, Canteen, Product, Order, OrderItem, QueueToken, Payment, OrderStatusHistory
from backend.services.queue_service import calculate_queue_position


class TestCanteenWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()
        init_db()

    def _login_student(self):
        login_res = self.client.post("/api/auth/login", json={
            "email": "student@rajalakshmi.edu.in",
            "password": "student123"
        })
        if login_res.status_code != 200:
            self.client.post("/api/auth/register", json={
                "full_name": "Antigravity Student",
                "email": "student@rajalakshmi.edu.in",
                "password": "student123",
                "phone": "9876543210",
                "student_id": "251701999",
                "department": "Computer Science & Design (CSD)",
                "batch": "2025",
                "year": "1st Year (Semester 1 & 2)"
            })
            login_res = self.client.post("/api/auth/login", json={
                "email": "student@rajalakshmi.edu.in",
                "password": "student123"
            })
        self.assertEqual(login_res.status_code, 200)

    def _login_admin(self):
        admin_login = self.client.post("/api/auth/login", json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009",
            "admin_mode": True
        })
        self.assertEqual(admin_login.status_code, 200)

    def _place_order(self, notes=""):
        self._login_student()
        self.client.post("/api/cart/add", json={"product_id": 1, "quantity": 1, "force_switch": True})
        res = self.client.post("/api/orders/checkout", json={
            "payment_method": "UPI_DEMO",
            "pickup_notes": notes,
            "is_demo": True
        })
        return res

    def test_01_three_stage_lifecycle_and_queue_fifo(self):
        """
        Verify that:
        1. Multiple orders placed at canteen are assigned strictly FIFO queue spots.
        2. Queue calculation accurately reports orders ahead and wait time without invented values.
        3. Counter QR scan advances order to 'Verified'.
        4. Handover confirmation advances order to 'Collected'.
        5. Collected orders clear from the active queue.
        """
        # Place Order A
        res_a = self._place_order(notes="Queue Order A")
        self.assertEqual(res_a.status_code, 201)
        data_a = res_a.get_json()
        order_id_a = data_a["order"]["id"]
        token_a = data_a["token"]

        # Place Order B
        res_b = self._place_order(notes="Queue Order B")
        self.assertEqual(res_b.status_code, 201)
        data_b = res_b.get_json()
        order_id_b = data_b["order"]["id"]
        token_b = data_b["token"]

        # Check detail for Order A (student perspective)
        det_a = self.client.get(f"/api/orders/{order_id_a}")
        self.assertEqual(det_a.status_code, 200)
        json_a = det_a.get_json()["order"]
        self.assertEqual(json_a["order_status"], "Placed")
        self.assertIn("queue_position", json_a)
        self.assertIn("orders_ahead", json_a)
        pos_a = json_a["queue_position"]
        ahead_a = json_a["orders_ahead"]

        # Check detail for Order B
        det_b = self.client.get(f"/api/orders/{order_id_b}")
        self.assertEqual(det_b.status_code, 200)
        json_b = det_b.get_json()["order"]
        self.assertEqual(json_b["order_status"], "Placed")
        self.assertEqual(json_b["queue_position"], pos_a + 1)
        self.assertEqual(json_b["orders_ahead"], ahead_a + 1)

        # Admin logs in and scans Order A at counter
        self._login_admin()
        qr_data_a = json_a.get("qr_data") or token_a
        scan_a = self.client.post("/api/admin/scanner/verify", json={"qr_data": qr_data_a})
        self.assertEqual(scan_a.status_code, 200)
        res_scan_a = scan_a.get_json()
        self.assertTrue(res_scan_a["success"])
        # Should now be auto-transitioned to Verified
        self.assertEqual(res_scan_a["order"]["order_status"], "Verified")
        self.assertTrue(res_scan_a["order"]["is_verified"])
        self.assertEqual(res_scan_a["order"]["estimated_wait_time"], "At Counter")
        self.assertIn("Collected", res_scan_a["order"]["allowed_next_actions"])

        # Check student detail for Order A: should now be Verified
        det_a_updated = self.client.get(f"/api/orders/{order_id_a}")
        self.assertEqual(det_a_updated.get_json()["order"]["order_status"], "Verified")
        self.assertTrue(det_a_updated.get_json()["order"]["is_verified"])

        # Admin confirms food handover for Order A (Verified -> Collected)
        col_res_a = self.client.post(f"/api/admin/orders/{order_id_a}/status", json={"status": "Collected"})
        self.assertEqual(col_res_a.status_code, 200)
        self.assertEqual(col_res_a.get_json()["order"]["order_status"], "Collected")

        # Now Order B's queue position should have decreased (ahead should now equal ahead_a)
        det_b_updated = self.client.get(f"/api/orders/{order_id_b}")
        json_b_updated = det_b_updated.get_json()["order"]
        self.assertEqual(json_b_updated["orders_ahead"], ahead_a)

        # Clean up Order B: Admin scans and marks collected
        qr_data_b = json_b.get("qr_data") or token_b
        self.client.post("/api/admin/scanner/verify", json={"qr_data": qr_data_b})
        self.client.post(f"/api/admin/orders/{order_id_b}/status", json={"status": "Collected"})

    def test_02_demo_advance_status_three_stages(self):
        """
        Verify faculty demo advance endpoint smoothly transitions:
        Placed -> Verified -> Collected -> Stops at Collected.
        """
        res = self._place_order(notes="Demo 3-Stage Advance")
        self.assertEqual(res.status_code, 201)
        order_id = res.get_json()["order"]["id"]

        # Advance 1: Placed -> Verified
        adv1 = self.client.post(f"/api/demo/advance-status/{order_id}")
        self.assertEqual(adv1.status_code, 200)
        self.assertEqual(adv1.get_json()["order_status"], "Verified")

        # Advance 2: Verified -> Collected
        adv2 = self.client.post(f"/api/demo/advance-status/{order_id}")
        self.assertEqual(adv2.status_code, 200)
        self.assertEqual(adv2.get_json()["order_status"], "Collected")

        # Advance 3: At terminal stage Collected, stays Collected
        adv3 = self.client.post(f"/api/demo/advance-status/{order_id}")
        self.assertEqual(adv3.status_code, 200)
        self.assertEqual(adv3.get_json()["order_status"], "Collected")

    def test_03_duplicate_scan_and_already_collected_protection(self):
        """
        Verify re-scanning an already-collected order safely flags is_already_collected
        and prevents duplicate handovers.
        """
        res = self._place_order(notes="Duplicate Protection Test")
        self.assertEqual(res.status_code, 201)
        order_id = res.get_json()["order"]["id"]
        token = res.get_json()["token"]

        self._login_admin()
        # Scan and mark Collected
        self.client.post("/api/admin/scanner/verify", json={"qr_data": token})
        self.client.post(f"/api/admin/orders/{order_id}/status", json={"status": "Collected"})

        # Re-scan
        rescan = self.client.post("/api/admin/scanner/verify", json={"qr_data": token})
        self.assertEqual(rescan.status_code, 200)
        rescan_json = rescan.get_json()["order"]
        self.assertTrue(rescan_json["is_already_collected"])
        self.assertEqual(rescan_json["allowed_next_actions"], [])


if __name__ == "__main__":
    unittest.main()
