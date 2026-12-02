# 🏛️ REC Canteen Connect — System Documentation & Continuation Guide

**Rajalakshmi Engineering College (REC), Chennai**  
*Autonomous Institution Affiliated to Anna University | NAAC 'A++' Accredited*  
*Project Repository:* `C:\Users\Bharath\.gemini\antigravity\scratch\rec-canteen-connect`  
*Project Archive:* `C:\Users\Bharath\.gemini\antigravity\scratch\rec-canteen-connect.zip` (11.84 MB, 280 files)

---

## 1. Executive Summary & Latest Refinements

In this update, the navigation bar and hero layout were streamlined according to requirements:

1. **Removed Demo Hub from Navigation Header**:
   - Removed `🎓 Demo Hub` from top navigation in [`frontend/index.html`](file:///C:/Users/Bharath/.gemini/antigravity/scratch/rec-canteen-connect/frontend/index.html), [`frontend/canteens.html`](file:///C:/Users/Bharath/.gemini/antigravity/scratch/rec-canteen-connect/frontend/canteens.html), and [`frontend/menu.html`](file:///C:/Users/Bharath/.gemini/antigravity/scratch/rec-canteen-connect/frontend/menu.html).
   - Left 5 cleanly balanced nav items: `Home`, `Categories ▼`, `All Canteens`, `📽️ Showcase`, and `Track Orders`.

2. **Pixel-Perfect Alignment of Navigation Columns**:
   - Standardized height (`38px`), padding (`8px 14px`), and line-height across `.nav-link` and `.nav-dropdown-btn` in [`frontend/css/rec-theme.css`](file:///C:/Users/Bharath/.gemini/antigravity/scratch/rec-canteen-connect/frontend/css/rec-theme.css).
   - Balanced `.nav-links` gap to `20px` to maintain ample clearance between the official REC logo and header action buttons (`Cart`, `Login`, `Register`).

3. **Neat Hero Content Action Column**:
   - Removed the semi-transparent `🎓 Faculty Demo Hub` button from the homepage hero banner in [`frontend/index.html`](file:///C:/Users/Bharath/.gemini/antigravity/scratch/rec-canteen-connect/frontend/index.html).
   - Styled the remaining two hero buttons (`🏫 Explore All 12 Canteens` in Primary Purple Gradient, `📽️ Start Product Showcase` in Warm Gold) with balanced `btn-md` dimensions and 14px gap.

4. **Isolated Floating Demo Bar**:
   - Updated [`frontend/js/demo.js`](file:///C:/Users/Bharath/.gemini/antigravity/scratch/rec-canteen-connect/frontend/js/demo.js) so `#faculty-demo-bar` is only injected when explicitly visiting `/demo` or with `?demo=true` query param, keeping standard student browsing uncluttered.

---

## 2. Technology Stack & Database Architecture

- **Backend:** Python 3.11, Flask, SQLAlchemy ORM, PyMySQL, BCrypt password hashing.
- **Frontend:** Vanilla HTML5, CSS3, ES6 JavaScript, Fetch API (Zero Node.js/npm dependencies).
- **Relational Database:** MySQL 8.4 on `127.0.0.1:3306`, Database: `rec_canteen_db`, User: `root`, Password: `Bharath@123`.
- **Automatic Fallback:** Automatic SQLite fallback (`database/canteen.db`) if MySQL service is paused or undergoing maintenance.
- **SQL Dump:** Ready-to-import dump generated at [`database/rec_canteen_mysql.sql`](file:///C:/Users/Bharath/.gemini/antigravity/scratch/rec-canteen-connect/database/rec_canteen_mysql.sql).

### Seeded Campus Canteens (12 Outlets)
1. Black Bug Canteen (Main Food Court)
2. Cafe Seva (Main Food Court)
3. Domino's Pizza Counter (Main Food Court)
4. Hut Cafe (Academic Quad)
5. RSC Mart & Refreshments (Hostel Zone)
6. Hot Chips Express (Engineering Block)
7. Fresh Juice World (Sports Complex)
8. Nescafe Kiosk (Central Library)
9. Subway Counter (Food Court Ground Floor)
10. Tea Talkies (Mech & Auto Block)
11. REC Bakery & Confectionery (Main Canteen Annexe)
12. Green Leaf Healthy Eats (Indoor Sports Arena)

### Pre-Configured Administrator Credentials
- **Admin 1:** `bharath.s.2025.csd@rajalakshmi.edu.in` | Password: `[Protected / BCrypt]`
- **Admin 2:** `abdulrahim.u.2025.csd@rajalakshmi.edu.in` | Password: `[Protected / BCrypt]`

---

## 3. Automated Test Suite (10/10 Passing)

Run the verification suite:
```powershell
cd C:\Users\Bharath\.gemini\antigravity\scratch\rec-canteen-connect
..\python311\python.exe tests\test_api.py
```

### Test Coverage Summary:
- `test_01_public_canteen_directory`: Verified 12 campus canteens active.
- `test_02_canteen_menu_and_customizations`: Verified 24 menu products for Black Bug.
- `test_03_registration_metadata`: Verified 19 engineering departments and 9 batch years.
- `test_04_cart_and_order_placement`: Verified cross-canteen cart conflict detection, dynamic item quantity updates, order creation, and inventory deduction.
- `test_05_admin_security_rbac`: Verified unauthorized student access to admin routes is blocked with HTTP 403.
- `test_06_admin_order_lifecycle`: Verified designated admins, live metrics dashboard, and status transitions.
- `test_07_qr_token_verification`: Verified token scanning and kitchen order verification.
- `test_08_faculty_demo_isolation`: Verified demo order placement and clean reset.
- `test_09_all_canteens_and_product_images_audit`: Verified 12/12 canteen banners and 121/121 product photos.
- `test_10_admin_crud_and_receipt_flow`: Verified admin product addition, UPI checkout QR generation, printable receipt rendering, and product deletion.

---

## 4. Running the Application

To run the server locally:
```powershell
cd C:\Users\Bharath\.gemini\antigravity\scratch\rec-canteen-connect
..\python311\python.exe backend\app.py
```
Open in browser:
- **Student Home:** [http://127.0.0.1:5000/](http://127.0.0.1:5000/)
- **Campus Outlets:** [http://127.0.0.1:5000/canteens](http://127.0.0.1:5000/canteens)
- **Menu Sample (Black Bug):** [http://127.0.0.1:5000/menu/1](http://127.0.0.1:5000/menu/1)
- **Interactive Showcase:** [http://127.0.0.1:5000/showcase](http://127.0.0.1:5000/showcase)
- **Admin Portal:** [http://127.0.0.1:5000/admin/login](http://127.0.0.1:5000/admin/login)
- **Demo Mode (Direct Access):** [http://127.0.0.1:5000/demo](http://127.0.0.1:5000/demo)
