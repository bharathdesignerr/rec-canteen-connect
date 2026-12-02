import unittest
import os
import sys
import datetime
import zoneinfo

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import app
from backend.database import db_session
from backend.models import Canteen, Product, User, Cart, CartItem, Role

class TestCanteenSearchAndClosing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        cls.client = app.test_client()
        try:
            cls.tz = zoneinfo.ZoneInfo("Asia/Kolkata")
        except Exception:
            cls.tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

    def test_01_all_12_canteens_default_closing_time_and_names(self):
        s = db_session()
        canteens = s.query(Canteen).order_by(Canteen.id.asc()).all()
        self.assertEqual(len(canteens), 12, "Must have exactly 12 campus canteens")
        
        # Check Canteen 2 name
        c2 = s.query(Canteen).filter_by(id=2).first()
        self.assertEqual(c2.name, "Cafe Seva (Shop 1)")
        self.assertEqual(c2.slug, "cafe-seva")
        
        # Check all closing times are 05:30 PM (informational metadata) and all are initially OPEN
        for c in canteens:
            self.assertEqual(c.closing_time, "05:30 PM", f"Canteen {c.name} closing time must be 05:30 PM")
            self.assertTrue(c.is_open, f"Canteen {c.name} must initially be open (is_open=True)")

    def test_02_admin_controlled_canteen_status_toggle(self):
        s = db_session()
        c = s.query(Canteen).filter_by(id=1).first() # Black Bug
        self.assertTrue(c.is_currently_open(), "Black Bug should initially be open")

        admin = s.query(User).filter(User.roles.any(name="admin")).first()
        self.assertIsNotNone(admin, "Admin user must exist")

        with self.client.session_transaction() as sess:
            sess["admin_user_id"] = admin.id
            sess["admin_email"] = admin.email
            sess["admin_name"] = admin.full_name
            sess["is_admin"] = True
            sess["user_id"] = admin.id
            sess["user_email"] = admin.email
            sess["user_name"] = admin.full_name
        
        # Admin closes Black Bug
        resp = self.client.post("/api/admin/canteens/1/status", json={"is_open": False})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertFalse(data["is_open"])

        # Check DB directly
        s.expire_all()
        c_closed = s.query(Canteen).filter_by(id=1).first()
        self.assertFalse(c_closed.is_open, "Black Bug must now be closed in database")
        self.assertFalse(c_closed.is_currently_open(), "is_currently_open must return False when is_open is False")

        # Other 11 canteens remain open
        other_open = s.query(Canteen).filter(Canteen.id != 1).all()
        for oc in other_open:
            self.assertTrue(oc.is_open, f"{oc.name} must remain open")

        # Verify /api/canteens endpoint reflects this
        c_api = self.client.get("/api/canteens").get_json()["canteens"]
        bb_api = next(x for x in c_api if x["id"] == 1)
        self.assertFalse(bb_api["is_open"])

        # Admin re-opens Black Bug
        resp_reopen = self.client.post("/api/admin/canteens/1/status", json={"is_open": True})
        self.assertEqual(resp_reopen.status_code, 200)
        s.expire_all()
        c_reopened = s.query(Canteen).filter_by(id=1).first()
        self.assertTrue(c_reopened.is_open, "Black Bug must now be re-opened in database")
        self.assertTrue(c_reopened.is_currently_open())

    def test_03_api_canteens_includes_is_open_and_search_metadata(self):
        resp = self.client.get("/api/canteens")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["count"], 12)
        
        for c in data["canteens"]:
            self.assertIn("is_open", c)
            self.assertIn("status_text", c)
            self.assertIn("next_opening", c)
            self.assertIn("menu_items", c)
            self.assertIn("categories", c)
            self.assertIsInstance(c["menu_items"], list)
            self.assertGreater(len(c["menu_items"]), 0, f"{c['name']} should have menu items")

    def test_04_search_matching_simulation(self):
        resp = self.client.get("/api/canteens")
        canteens = resp.get_json()["canteens"]
        
        def search_canteens(query):
            q = query.lower().strip()
            return [
                c for c in canteens if
                q in c["name"].lower() or
                q in (c.get("tagline") or "").lower() or
                q in (c.get("description") or "").lower() or
                q in (c.get("location") or "").lower() or
                q in (c.get("code") or "").lower() or
                any(q in item.lower() for item in c.get("menu_items", [])) or
                any(q in cat.lower() for cat in c.get("categories", []))
            ]
        
        # 1. Single letter "b"
        res_b = search_canteens("b")
        self.assertGreater(len(res_b), 0, "Typing 'b' must return matching canteens")
        b_names = [c["name"] for c in res_b]
        self.assertIn("Black Bug", b_names)
        
        # 2. Search for food item "Pizza"
        res_pizza = search_canteens("Pizza")
        pizza_names = [c["name"] for c in res_pizza]
        self.assertIn("Domino's Veg Express", pizza_names)
        
        # 3. Search for food item "Dosa"
        res_dosa = search_canteens("Dosa")
        dosa_names = [c["name"] for c in res_dosa]
        self.assertIn("Cafe Seva (Shop 1)", dosa_names)
        
        # 4. Search for location "Library"
        res_lib = search_canteens("Library")
        lib_names = [c["name"] for c in res_lib]
        self.assertIn("Hotspot", lib_names)
        
        # 5. Search for "Juice"
        res_juice = search_canteens("Juice")
        juice_names = [c["name"] for c in res_juice]
        self.assertIn("Fresh Juice Corner", juice_names)
        
        # 6. Reset search (empty string) returns all 12
        res_empty = search_canteens("")
        self.assertEqual(len(res_empty), 12, "Reset search must return all 12 canteens")

    def test_05_checkout_blocked_when_canteen_closed(self):
        s = db_session()
        student = s.query(User).filter(User.roles.any(name="student")).first()
        self.assertIsNotNone(student, "Student user must exist")

        with self.client.session_transaction() as sess:
            sess["student_user_id"] = student.id
            sess["student_email"] = student.email
            sess["student_name"] = student.full_name
            sess["user_id"] = student.id
            sess["user_email"] = student.email
            sess["user_name"] = student.full_name
        
        # 1. Close Canteen 1 manually in DB
        c1 = s.query(Canteen).filter_by(id=1).first()
        c1.is_open = False
        s.commit()

        # Checkout while closed must fail with HTTP 400
        resp = self.client.post("/api/orders/checkout", json={
            "canteen_id": 1,
            "items": [{"product_id": 1, "quantity": 1}],
            "payment_method": "UPI_DEMO",
            "is_demo": True
        })
        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("closed", data["error"].lower())

        # 2. Re-open Canteen 1
        c1.is_open = True
        s.commit()

        # Checkout while open proceeds successfully
        resp_open = self.client.post("/api/orders/checkout", json={
            "canteen_id": 1,
            "items": [{"product_id": 1, "quantity": 1}],
            "payment_method": "UPI_DEMO",
            "is_demo": True
        })
        self.assertEqual(resp_open.status_code, 201)
        self.assertTrue(resp_open.get_json()["success"])

    def test_06_all_product_images_exist_and_verified(self):
        s = db_session()
        products = s.query(Product).order_by(Product.id.asc()).all()
        self.assertEqual(len(products), 122)
        
        # Product 122 must point to /images/food/veg-roll.jpg
        p122 = s.query(Product).filter_by(id=122).first()
        self.assertEqual(p122.image_url, "/images/food/veg-roll.jpg")

        # Explicitly verify Cafe Seva (Shop 1) food photographs
        p37 = s.query(Product).filter_by(id=37).first() # Special Egg Puff
        self.assertEqual(p37.name, "Special Egg Puff")
        self.assertEqual(p37.image_url, "/images/food/egg-puff.jpg")

        p40 = s.query(Product).filter_by(id=40).first() # Kurkure Masala Munch (Pack)
        self.assertEqual(p40.name, "Kurkure Masala Munch (Pack)")
        self.assertEqual(p40.image_url, "/images/food/kurkure.jpg")

        p41 = s.query(Product).filter_by(id=41).first() # Lay's Magic Masala (Pack)
        self.assertEqual(p41.name, "Lay's Magic Masala (Pack)")
        self.assertEqual(p41.image_url, "/images/food/lays.jpg")
        
        # Check all image files on disk
        for p in products:
            rel = p.image_url.lstrip("/")
            full = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend")), rel)
            self.assertTrue(os.path.exists(full), f"Missing image for {p.name}: {full}")
            self.assertGreater(os.path.getsize(full), 1000, f"Image file too small: {full}")

        # Check Cafe Seva specific high-res photographic assets
        for p_id in (37, 40, 41):
            prod = s.query(Product).filter_by(id=p_id).first()
            p_path = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend")), prod.image_url.lstrip("/"))
            self.assertGreater(os.path.getsize(p_path), 500000, f"Authentic photo for {prod.name} must be > 500KB")

if __name__ == "__main__":
    unittest.main()
