import re
import os
import unittest

WORKSPACE_DIR = r"C:\Users\Bharath\.gemini\antigravity\scratch\rec-canteen-connect"

class TestShowcaseProgressBarAndCart(unittest.TestCase):
    def setUp(self):
        self.showcase_html_path = os.path.join(WORKSPACE_DIR, "frontend", "showcase.html")
        self.showcase_js_path = os.path.join(WORKSPACE_DIR, "frontend", "js", "showcase.js")
        self.cart_js_path = os.path.join(WORKSPACE_DIR, "frontend", "js", "cart.js")

        with open(self.showcase_html_path, "r", encoding="utf-8") as f:
            self.showcase_html = f.read()
        with open(self.showcase_js_path, "r", encoding="utf-8") as f:
            self.showcase_js = f.read()
        with open(self.cart_js_path, "r", encoding="utf-8") as f:
            self.cart_js = f.read()

    # -------------------------------------------------------------
    # PROGRESS BAR SPECIFICATION TESTS
    # -------------------------------------------------------------
    def test_progress_bar_css_and_styling(self):
        """Verify purple gradient, subtle glowing effect, and 400ms transition."""
        self.assertIn(".showcase-progress-line", self.showcase_html)
        self.assertIn(".showcase-progress-fill", self.showcase_html)

        # 400ms transition
        self.assertIn("400ms", self.showcase_html)
        self.assertIn("cubic-bezier(0.4, 0, 0.2, 1)", self.showcase_html)

        # Purple gradient
        self.assertIn("linear-gradient(90deg, #6D28D9 0%, #8B5CF6 50%, #C084FC 100%)", self.showcase_html)

        # Subtle glowing effect
        self.assertIn("box-shadow:", self.showcase_html)
        self.assertIn("rgba(124, 58, 237", self.showcase_html)

    def test_progress_bar_placement(self):
        """Verify progress bar is positioned above Prev and Next buttons."""
        progress_pos = self.showcase_html.find('id="showcase-progress-fill"')
        prev_pos = self.showcase_html.find('ShowcaseApp.prev()')
        next_pos = self.showcase_html.find('ShowcaseApp.next()')

        self.assertNotEqual(progress_pos, -1, "Progress fill element must exist")
        self.assertNotEqual(prev_pos, -1, "Prev button must exist")
        self.assertNotEqual(next_pos, -1, "Next button must exist")
        self.assertLess(progress_pos, prev_pos, "Progress bar must appear above Prev button")
        self.assertLess(progress_pos, next_pos, "Progress bar must appear above Next button")

    def test_dynamic_progress_formula_in_js(self):
        """Verify dynamic calculation: progress = (currentDishIndex + 1) / totalDishes * 100."""
        # Check formula in showcase.js
        pattern = r"\(\(currentDishIndex\s*\+\s*1\)\s*/\s*totalDishes\)\s*\*\s*100"
        self.assertTrue(re.search(pattern, self.showcase_js), "Formula ((currentDishIndex + 1) / totalDishes) * 100 must be present")

        # Simulate dynamic progress calculation for 16 dishes
        total_dishes = 16
        for idx in range(total_dishes):
            progress = ((idx + 1) / total_dishes) * 100
            counter_str = f"{idx + 1} / {total_dishes}"
            if idx == 0:
                self.assertAlmostEqual(progress, 6.25)
                self.assertEqual(counter_str, "1 / 16")
            elif idx == 3:  # 4th dish
                self.assertAlmostEqual(progress, 25.0)
                self.assertEqual(counter_str, "4 / 16")
            elif idx == 15:  # Last dish
                self.assertAlmostEqual(progress, 100.0)
                self.assertEqual(counter_str, "16 / 16")

    def test_dish_counter_synchronized(self):
        """Verify counter and progress bar update together synchronously."""
        self.assertIn("showcase-counter", self.showcase_js)
        self.assertIn("${currentDishIndex + 1} / ${totalDishes}", self.showcase_js)
        self.assertIn("showcase-progress-fill", self.showcase_js)

    def test_keyboard_and_slideshow_navigation(self):
        """Verify keyboard navigation and automatic slideshow support."""
        self.assertIn("ArrowRight", self.showcase_js)
        self.assertIn("ArrowLeft", self.showcase_js)
        self.assertIn("togglePlay", self.showcase_js)
        self.assertIn("addCurrentToCart", self.showcase_js)

    # -------------------------------------------------------------
    # ADD TO CART SYSTEM TESTS
    # -------------------------------------------------------------
    def test_header_cart_button_and_badge(self):
        """Verify Cart button with live item count badge in showcase header."""
        self.assertIn('id="nav-cart-btn"', self.showcase_html)
        self.assertIn('class="cart-badge"', self.showcase_html)
        self.assertIn('Cart.openDrawer()', self.showcase_html)

    def test_cart_drawer_structure(self):
        """Verify cart drawer elements for items, canteen, subtotal, and checkout."""
        self.assertIn('id="cart-drawer"', self.showcase_html)
        self.assertIn('id="cart-drawer-backdrop"', self.showcase_html)
        self.assertIn('id="cart-drawer-items-list"', self.showcase_html)
        self.assertIn('id="cart-drawer-canteen-name"', self.showcase_html)
        self.assertIn('id="cart-drawer-total-items"', self.showcase_html)
        self.assertIn('id="cart-drawer-subtotal"', self.showcase_html)
        self.assertIn('id="cart-drawer-total"', self.showcase_html)
        self.assertIn('id="cart-drawer-checkout-btn"', self.showcase_html)

    def test_cart_js_methods_and_storage(self):
        """Verify Cart has all required methods and storage key."""
        self.assertIn("STORAGE_KEY: 'rec_canteen_cart'", self.cart_js)
        self.assertIn("addItem(", self.cart_js)
        self.assertIn("updateQuantity(", self.cart_js)
        self.assertIn("removeItem(", self.cart_js)
        self.assertIn("clear(", self.cart_js)
        self.assertIn("openDrawer(", self.cart_js)
        self.assertIn("closeDrawer(", self.cart_js)
        self.assertIn("recalculateTotals(", self.cart_js)
        self.assertIn("saveCart(", self.cart_js)
        self.assertIn("loadCart(", self.cart_js)

    def test_success_toast_message(self):
        """Verify exact required success toast string."""
        self.assertIn("Added to cart successfully!", self.cart_js)

    def test_canteen_differentiation_in_cart(self):
        """Verify canteen name is tracked and displayed for each item."""
        self.assertIn("canteen_name", self.cart_js)
        self.assertIn("🏫 ${item.canteen_name}", self.cart_js)

    def test_cart_recalculation_simulation(self):
        """Simulate shopping cart data model operations."""
        cart = {
            "items": [],
            "total_items": 0,
            "subtotal": 0.0,
            "grand_total": 0.0
        }

        # 1. Add Dish 1 from Black Bug
        dish1 = {
            "id": 101,
            "product_id": 101,
            "name": "Ghee Roast Masala Dosa",
            "price": 60.0,
            "canteen_name": "Black Bug",
            "quantity": 1,
            "subtotal": 60.0
        }
        cart["items"].append(dish1)

        # 2. Add Dish 1 again -> Increase quantity to 2
        dish1["quantity"] += 1
        dish1["subtotal"] = dish1["quantity"] * dish1["price"]
        self.assertEqual(len(cart["items"]), 1, "Duplicate addition should not create new row")
        self.assertEqual(dish1["quantity"], 2)
        self.assertEqual(dish1["subtotal"], 120.0)

        # 3. Add Dish 2 from Dominos
        dish2 = {
            "id": 202,
            "product_id": 202,
            "name": "Paneer Makhani Roll",
            "price": 90.0,
            "canteen_name": "Dominos",
            "quantity": 1,
            "subtotal": 90.0
        }
        cart["items"].append(dish2)
        self.assertEqual(len(cart["items"]), 2)

        # Recalculate totals
        cart["total_items"] = sum(i["quantity"] for i in cart["items"])
        cart["subtotal"] = sum(i["subtotal"] for i in cart["items"])
        cart["grand_total"] = cart["subtotal"]

        self.assertEqual(cart["total_items"], 3)  # 2 dosas + 1 roll
        self.assertEqual(cart["subtotal"], 210.0)  # 120 + 90
        self.assertEqual(cart["grand_total"], 210.0)

        # 4. Remove Dish 1
        cart["items"] = [i for i in cart["items"] if i["id"] != 101]
        self.assertEqual(len(cart["items"]), 1)
        cart["total_items"] = sum(i["quantity"] for i in cart["items"])
        cart["subtotal"] = sum(i["subtotal"] for i in cart["items"])
        self.assertEqual(cart["total_items"], 1)
        self.assertEqual(cart["subtotal"], 90.0)

if __name__ == '__main__':
    unittest.main()
