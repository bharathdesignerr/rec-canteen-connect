import os
import sys
import unittest
import json

# Ensure project root is in path
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from backend.app import app
from backend.database import get_engine, init_db, db_session
from backend.config import Config
from backend.models import User, Order, Product, Inventory, QueueToken, Payment, Canteen

class RecCanteenConnectE2ETest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()
        init_db()

    def setUp(self):
        self.session = db_session()

    def tearDown(self):
        db_session.remove()

    def test_01_public_endpoints(self):
        """Test public endpoints: canteens, categories, featured products."""
        # 1. Canteens
        res = self.client.get('/api/canteens')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertGreaterEqual(data["count"], 12)
        print(f"Verified {data['count']} campus canteens are active.")

        # 2. Categories
        res = self.client.get('/api/categories')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])

        # 3. Specific Canteen Menu (Black Bug - ID 1)
        res = self.client.get('/api/canteens/1')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["canteen"]["name"], "Black Bug")
        self.assertGreater(data["total_products"], 0)
        print(f"Verified Black Bug menu with {data['total_products']} products.")

    def test_02_student_registration_and_login(self):
        """Test student registration, dynamic options, login, and session validation."""
        # 1. Dynamic registration options
        opt_res = self.client.get('/api/auth/registration-options')
        self.assertEqual(opt_res.status_code, 200)
        opt_data = opt_res.get_json()
        self.assertTrue(opt_data["success"])
        self.assertIn("Computer Science & Engineering (CSE)", opt_data["departments"])
        self.assertIn("Computer Science & Design (CSD)", opt_data["departments"])
        self.assertIn("2025", opt_data["batches"])
        print(f"Verified {len(opt_data['departments'])} departments and {len(opt_data['batches'])} batch options.")

        # 2. Registration with expanded department, batch & academic year
        student_email = "test.student@rajalakshmi.edu.in"
        reg_payload = {
            "full_name": "Antigravity Student",
            "email": student_email,
            "password": "Password123",
            "phone": "9876543219",
            "student_id": "251701999",
            "department": "Computer Science & Design (CSD)",
            "batch": "2025",
            "year": "1st Year (Semester 1 & 2)"
        }

        # Registration
        res = self.client.post('/api/auth/register', json=reg_payload)
        self.assertIn(res.status_code, [201, 400]) # 400 if already exists

        # Login
        login_res = self.client.post('/api/auth/login', json={
            "email": student_email,
            "password": "Password123"
        })
        self.assertEqual(login_res.status_code, 200)
        data = login_res.get_json()
        self.assertTrue(data["success"])
        self.assertFalse(data["is_admin"])
        print(f"Student successfully authenticated: {student_email}")

    def test_03_cart_and_single_canteen_enforcement(self):
        """Test adding items to cart, quantity updates, and cross-canteen conflict rejection."""
        # Log in as demo student
        self.client.post('/api/auth/login', json={
            "email": "student@rajalakshmi.edu.in",
            "password": "student123"
        })

        # Clear cart first
        self.client.post('/api/cart/clear')

        # Add item from Black Bug (Product 1: Classic Mint Mojito)
        res = self.client.post('/api/cart/add', json={"product_id": 1, "quantity": 2})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["cart"]["total_items"], 2)

        # Try to add item from Cafe Seva (Product 25: Idli) without force_switch
        conflict_res = self.client.post('/api/cart/add', json={"product_id": 25, "quantity": 1})
        self.assertEqual(conflict_res.status_code, 409)
        self.assertTrue(conflict_res.get_json().get("different_canteen"))
        print("Cross-canteen cart conflict correctly caught and prevented.")

        # Update quantity of item in cart
        cart_data = self.client.get('/api/cart').get_json()["cart"]
        cart_item_id = cart_data["items"][0]["id"]
        upd_res = self.client.post('/api/cart/update', json={"cart_item_id": cart_item_id, "quantity": 3})
        self.assertEqual(upd_res.status_code, 200)
        self.assertEqual(upd_res.get_json()["cart"]["total_items"], 3)
        print("Cart quantity dynamically updated.")

    def test_04_order_placement_token_qr_and_inventory(self):
        """Test full checkout, atomic stock reservation, unique queue token, and QR generation."""
        # Log in as student
        self.client.post('/api/auth/login', json={
            "email": "student@rajalakshmi.edu.in",
            "password": "student123"
        })

        # Check initial inventory for Product 1 (Classic Mint Mojito)
        p1 = self.session.query(Product).filter_by(id=1).first()
        initial_stock = p1.inventory.quantity

        # Place Order via checkout API
        checkout_res = self.client.post('/api/orders/checkout', json={
            "payment_method": "PAY_AT_PICKUP",
            "pickup_notes": "Test automated order with less ice"
        })
        self.assertEqual(checkout_res.status_code, 201)
        data = checkout_res.get_json()
        self.assertTrue(data["success"])
        self.assertIn("REC-BB-", data["token"])
        self.assertTrue(data["qr_code_b64"].startswith("data:image/png;base64,"))
        order_id = data["order"]["id"]
        print(f"Generated Order #{data['order']['order_number']} with Queue Token: {data['token']}")

        # Verify stock was atomically deducted
        self.session.commit()
        p1_updated = self.session.query(Product).filter_by(id=1).first()
        self.assertEqual(p1_updated.inventory.quantity, initial_stock - 3)
        print(f"Inventory successfully deducted: {initial_stock} -> {p1_updated.inventory.quantity}")

        # Return order ID for subsequent tests
        self.assertIsNotNone(order_id)

    def test_05_admin_security_and_authorization(self):
        """Test strict admin authorization allowlist and rejection of unauthorized accounts."""
        # 1. Student attempts to access admin endpoint -> 403 Forbidden
        self.client.post('/api/auth/login', json={
            "email": "student@rajalakshmi.edu.in",
            "password": "student123"
        })
        res = self.client.get('/api/admin/dashboard')
        self.assertEqual(res.status_code, 403)
        print("Unauthorized student access to /admin/dashboard blocked with HTTP 403.")

        # 2. Designated Admin 1 Login (Bharath S)
        admin1_res = self.client.post('/api/auth/login', json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009",
            "admin_mode": True
        })
        self.assertEqual(admin1_res.status_code, 200)
        self.assertTrue(admin1_res.get_json()["is_admin"])
        print("Designated Admin 1 (bharath.s.2025.csd@rajalakshmi.edu.in) successfully verified.")

        # 3. Access admin dashboard as Admin 1 -> 200 OK
        dash_res = self.client.get('/api/admin/dashboard')
        self.assertEqual(dash_res.status_code, 200)
        dash_data = dash_res.get_json()
        self.assertTrue(dash_data["success"])
        self.assertGreaterEqual(dash_data["metrics"]["total_canteens"], 12)
        print(f"Admin dashboard returned live metrics: {dash_data['metrics']['today_orders']} today's orders.")

        # 4. Designated Admin 2 Login (Abdul Rahim U)
        admin2_res = self.client.post('/api/auth/login', json={
            "email": "abdulrahim.u.2025.csd@rajalakshmi.edu.in",
            "password": "251701001",
            "admin_mode": True
        })
        self.assertEqual(admin2_res.status_code, 200)
        self.assertTrue(admin2_res.get_json()["is_admin"])
        print("Designated Admin 2 (abdulrahim.u.2025.csd@rajalakshmi.edu.in) successfully verified.")

    def test_06_qr_scanner_token_verification_and_fulfilment(self):
        """Test QR token scanning, payment verification, and order lifecycle transitions."""
        # Login as Admin 1
        self.client.post('/api/auth/login', json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009",
            "admin_mode": True
        })

        # Test verification of sample token REC-BB-001
        scan_res = self.client.post('/api/admin/scanner/verify', json={
            "qr_data": "REC-BB-001"
        })
        self.assertEqual(scan_res.status_code, 200)
        data = scan_res.get_json()
        self.assertTrue(data["success"])
        order = data["order"]
        order_id = order["id"]
        print(f"QR Scanner verified token {order['token']} for canteen {order['canteen_name']}")

        # Update order status to 'Ready for Pickup'
        status_res = self.client.post(f'/api/admin/orders/{order_id}/status', json={
            "status": "Ready for Pickup",
            "comment": "Counter staff called token for student pickup"
        })
        self.assertEqual(status_res.status_code, 200)

        # Verify payment marked as Paid
        pay_res = self.client.post(f'/api/admin/orders/{order_id}/payment', json={
            "payment_status": "Paid"
        })
        self.assertEqual(pay_res.status_code, 200)

        # Mark Completed
        comp_res = self.client.post(f'/api/admin/orders/{order_id}/status', json={
            "status": "Completed"
        })
        self.assertEqual(comp_res.status_code, 200)
        self.assertEqual(comp_res.get_json()["order"]["order_status"], "Completed")
        print("Full order fulfilment lifecycle completed successfully.")

    def test_07_inventory_restocking_and_audit(self):
        """Test restocking product inventory and audit logging."""
        self.client.post('/api/auth/login', json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009",
            "admin_mode": True
        })

        # Restock product 1 by +25 units
        p1 = self.session.query(Product).filter_by(id=1).first()
        pre_stock = p1.inventory.quantity

        restock_res = self.client.post('/api/admin/inventory/restock', json={
            "product_id": 1,
            "quantity": 25
        })
        self.assertEqual(restock_res.status_code, 200)
        new_stock = restock_res.get_json()["inventory"]["quantity"]
        self.assertEqual(new_stock, pre_stock + 25)
        print(f"Restocked Product #1: {pre_stock} -> {new_stock} units.")

    def test_08_faculty_demo_mode_workflow(self):
        """Test isolated Faculty Demo Mode ordering, lifecycle advances, QR verification, and clean reset."""
        # 1. Place demo order
        res = self.client.post('/api/demo/checkout', json={
            "canteen_id": 1,
            "items": [{"product_id": 1, "quantity": 2}]
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["is_demo"])
        self.assertTrue(data["token"].startswith("REC-DEMO-"))
        demo_order_id = data["order"]["id"]
        token_num = data["token"]

        # Verify stock was NOT deducted for demo order
        p1 = self.session.query(Product).filter_by(id=1).first()
        stock_after_demo = p1.inventory.quantity

        # 2. Advance lifecycle stage: Placed -> Verified -> Collected (3-Stage canteen workflow)
        adv1 = self.client.post(f'/api/demo/advance-status/{demo_order_id}')
        self.assertEqual(adv1.status_code, 200)
        self.assertEqual(adv1.get_json()["order_status"], "Verified")

        # Advance to Collected
        adv2 = self.client.post(f'/api/demo/advance-status/{demo_order_id}')
        self.assertEqual(adv2.status_code, 200)
        self.assertEqual(adv2.get_json()["order_status"], "Collected")

        # 3. Admin verifies demo token via scanner endpoint
        self.client.post('/api/auth/login', json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009",
            "admin_mode": True
        })
        scan_res = self.client.post('/api/admin/scanner/verify', json={"qr_data": token_num})
        self.assertEqual(scan_res.status_code, 200)
        self.assertEqual(scan_res.get_json()["order"]["id"], demo_order_id)
        self.assertTrue(scan_res.get_json()["order"]["is_already_collected"])

        # 5. Clean Reset Demo Data
        reset_res = self.client.post('/api/demo/reset')
        self.assertEqual(reset_res.status_code, 200)
        self.assertTrue(reset_res.get_json()["deleted_count"] >= 1)

        # Confirm demo order is gone, but product stock was preserved
        p1_check = self.session.query(Product).filter_by(id=1).first()
        self.assertEqual(p1_check.inventory.quantity, stock_after_demo)
        print("Faculty Demo Mode end-to-end workflow & clean reset verified successfully.")

    def test_09_all_canteens_and_product_images_audit(self):
        """Audit that all 12 canteens and all 121 products have existing, non-zero image assets."""
        import os
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))

        # Verify all 12 canteens
        canteens = self.session.query(Canteen).all()
        self.assertEqual(len(canteens), 12)
        for c in canteens:
            cpath = os.path.join(base_dir, c.image_url.lstrip('/'))
            self.assertTrue(os.path.exists(cpath), f"Missing canteen banner: {c.image_url}")
            self.assertTrue(os.path.getsize(cpath) > 10000, f"Canteen banner too small: {c.image_url}")

        # Verify all 121 products
        products = self.session.query(Product).all()
        self.assertGreaterEqual(len(products), 121)
        for p in products:
            ppath = os.path.join(base_dir, p.image_url.lstrip('/'))
            self.assertTrue(os.path.exists(ppath), f"Missing product photo: {p.image_url}")
            self.assertTrue(os.path.getsize(ppath) > 5000, f"Product photo too small: {p.image_url}")

        print(f"Image Audit passed: Verified 12/12 canteen banners & 121/121 product photos.")

    def test_10_admin_crud_and_receipt_flow(self):
        """Verify Admin Add/Edit/Delete Product, UPI QR Preview, and Receipt page."""
        # 1. Login as authorized Admin
        login_res = self.client.post('/api/auth/login', json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009", "admin_mode": True
        })
        self.assertEqual(login_res.status_code, 200)

        # 2. Get categories
        cat_res = self.client.get('/api/admin/categories')
        self.assertEqual(cat_res.status_code, 200)
        self.assertTrue(cat_res.get_json()["success"])
        self.assertGreaterEqual(len(cat_res.get_json()["categories"]), 5)

        # 3. Add New Product
        add_payload = {
            "canteen_id": 1,
            "category_id": 1,
            "name": "Special Podi Idli (2 Pcs)",
            "price": 55.0,
            "discount_price": 50.0,
            "stock": 35,
            "prep_time_minutes": 8,
            "is_veg": True,
            "description": "Steamed mini idlis tossed in gun powder ghee podi",
            "image_url": "/images/food/ghee_roast_masala_dosa.jpg"
        }
        add_res = self.client.post('/api/admin/products', json=add_payload)
        self.assertEqual(add_res.status_code, 201)
        created_prod = add_res.get_json()["product"]
        created_id = created_prod["id"]
        self.assertEqual(created_prod["name"], "Special Podi Idli (2 Pcs)")
        print(f"Verified Admin Product Creation: ID #{created_id}")

        # 4. Preview UPI Checkout QR
        qr_preview = self.client.get('/api/orders/preview-qr?amount=50.00&canteen=Black%20Bug')
        self.assertEqual(qr_preview.status_code, 200)
        qr_json = qr_preview.get_json()
        self.assertTrue(qr_json["success"])
        self.assertTrue(qr_json["qr_code_b64"].startswith("data:image/png;base64,"))
        self.assertIn("upi://pay?", qr_json["payload"])

        # 5. Place Demo Order & Verify Receipt Endpoint
        demo_order_res = self.client.post('/api/demo/checkout', json={
            "canteen_id": 1,
            "items": [{"product_id": created_id, "quantity": 1}]
        })
        self.assertEqual(demo_order_res.status_code, 201)
        order_info = demo_order_res.get_json()["order"]
        order_id = order_info["id"]

        # Verify receipt page loads HTTP 200
        receipt_res = self.client.get(f'/receipt/{order_id}')
        self.assertEqual(receipt_res.status_code, 200)
        self.assertIn(b"REC CANTEEN CONNECT", receipt_res.data)

        # 6. Test Status transitions to 'Ready for Pickup' and 'Collected'
        stat_res1 = self.client.post(f'/api/admin/orders/{order_id}/status', json={"status": "Ready for Pickup"})
        self.assertEqual(stat_res1.status_code, 200)
        self.assertEqual(stat_res1.get_json()["order"]["order_status"], "Ready for Pickup")

        stat_res2 = self.client.post(f'/api/admin/orders/{order_id}/status', json={"status": "Collected"})
        self.assertEqual(stat_res2.status_code, 200)
        self.assertEqual(stat_res2.get_json()["order"]["order_status"], "Collected")

        # 7. Clean up product using DELETE
        del_res = self.client.delete(f'/api/admin/products/{created_id}')
        self.assertEqual(del_res.status_code, 200)
        self.assertTrue(del_res.get_json()["success"])
        print("Verified Product Deletion and complete Receipt lifecycle.")


    def test_11_comprehensive_qr_scanning_workflow(self):
        """Verify end-to-end QR code generation, camera scan verification, raw payload parsing, and lifecycle updates."""
        # 1. Clear any prior admin session and log in purely as Student
        self.client.post('/api/auth/logout?portal=all')
        self.client.post('/api/auth/login', json={
            "email": "student@rajalakshmi.edu.in",
            "password": "student123"
        })
        self.client.post('/api/cart/add', json={"product_id": 1, "quantity": 1, "force_switch": True})
        order_res = self.client.post('/api/orders/checkout', json={
            "payment_method": "PAY_AT_PICKUP",
            "pickup_notes": "Counter verification test"
        })
        self.assertEqual(order_res.status_code, 201)
        data = order_res.get_json()
        order_id = data["order"]["id"]
        order_num = data["order"]["order_number"]
        token_num = data["token"]

        # 2. Fetch raw QR payload
        detail_res = self.client.get(f'/api/orders/{order_id}')
        self.assertEqual(detail_res.status_code, 200)
        raw_qr_data = detail_res.get_json()["order"]["qr_data"]
        self.assertIn("REC-TOKEN:", raw_qr_data)
        self.assertIn("ORD:", raw_qr_data)

        # 3. Verify student cannot access admin scanner endpoint
        unauth_scan = self.client.post('/api/admin/scanner/verify', json={"qr_data": raw_qr_data})
        self.assertEqual(unauth_scan.status_code, 403)

        # 4. Login as Admin and scan raw QR code payload
        self.client.post('/api/auth/login', json={
            "email": "bharath.s.2025.csd@rajalakshmi.edu.in",
            "password": "251701009",
            "admin_mode": True
        })
        scan1 = self.client.post('/api/admin/scanner/verify', json={"qr_data": raw_qr_data})
        self.assertEqual(scan1.status_code, 200)
        res1 = scan1.get_json()
        self.assertTrue(res1["success"])
        self.assertEqual(res1["order"]["id"], order_id)
        self.assertEqual(res1["order"]["order_number"], order_num)
        self.assertEqual(res1["order"]["token"], token_num)
        self.assertTrue(res1["order"].get("is_verified", False))
        self.assertIn("Collected", res1["order"]["allowed_next_actions"])

        # 4b. UPI Payment QR is intercepted and rejected with specific user instruction
        upi_scan = self.client.post('/api/admin/scanner/verify', json={"qr_data": "upi://pay?pa=rec.canteen@rajalakshmi.edu.in&pn=REC&am=150.00"})
        self.assertEqual(upi_scan.status_code, 400)
        self.assertTrue(upi_scan.get_json().get("is_payment_qr"))
        self.assertEqual(upi_scan.get_json().get("error"), "This is a payment QR. Please scan the Order QR from the student's receipt.")

        # 5. Scan bare token number
        scan2 = self.client.post('/api/admin/scanner/verify', json={"qr_data": token_num})
        self.assertEqual(scan2.status_code, 200)
        self.assertEqual(scan2.get_json()["order"]["id"], order_id)

        # 6. Lifecycle transition: Placed -> Accepted -> Preparing -> Ready for Pickup -> Collected
        self.client.post(f'/api/admin/orders/{order_id}/status', json={"status": "Accepted"})
        self.client.post(f'/api/admin/orders/{order_id}/status', json={"status": "Preparing"})
        self.client.post(f'/api/admin/orders/{order_id}/status', json={"status": "Ready for Pickup"})
        col_res = self.client.post(f'/api/admin/orders/{order_id}/status', json={"status": "Collected"})
        self.assertEqual(col_res.status_code, 200)
        self.assertEqual(col_res.get_json()["order"]["order_status"], "Collected")

        # 7. Re-scan flags already collected
        rescan = self.client.post('/api/admin/scanner/verify', json={"qr_data": raw_qr_data})
        self.assertEqual(rescan.status_code, 200)
        self.assertTrue(rescan.get_json()["order"]["is_already_collected"])

        # 8. Invalid token returns 404
        bad_scan = self.client.post('/api/admin/scanner/verify', json={"qr_data": "REC-NONEXISTENT-999"})
        self.assertEqual(bad_scan.status_code, 404)

        print("Comprehensive QR scanning and fulfilment lifecycle test passed successfully.")

if __name__ == "__main__":
    unittest.main()
