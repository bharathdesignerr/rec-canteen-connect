import os
import sys

# Ensure root directory is in sys.path
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from flask import Flask, send_from_directory, jsonify, session, redirect
from flask_cors import CORS

from backend.config import Config
from backend.database import init_db, db_session
from backend.session_interface import DualCookieSessionInterface
from backend.routes.auth_routes import auth_bp
from backend.routes.student_routes import student_bp
from backend.routes.order_routes import order_bp
from backend.routes.admin_routes import admin_bp

app = Flask(__name__, static_folder=Config.FRONTEND_DIR, static_url_path="")
app.config.from_object(Config)
app.session_interface = DualCookieSessionInterface()
CORS(app, supports_credentials=True)

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(student_bp)
app.register_blueprint(order_bp)
app.register_blueprint(admin_bp)

@app.teardown_appcontext
def shutdown_session(exception=None):
    db_session.remove()

# ----------------- FRONTEND PAGE ROUTES -----------------

@app.route("/")
def page_home():
    return send_from_directory(Config.FRONTEND_DIR, "index.html")

@app.route("/login")
def page_login():
    return send_from_directory(Config.FRONTEND_DIR, "login.html")

@app.route("/register")
def page_register():
    return send_from_directory(Config.FRONTEND_DIR, "register.html")

@app.route("/canteens")
def page_canteens():
    return send_from_directory(Config.FRONTEND_DIR, "canteens.html")

@app.route("/canteens/<int:canteen_id>")
@app.route("/canteens/<int:canteen_id>/")
@app.route("/canteen/<int:canteen_id>")
@app.route("/canteen/<int:canteen_id>/")
def page_menu(canteen_id):
    return send_from_directory(Config.FRONTEND_DIR, "menu.html")

@app.route("/cart")
def page_cart():
    return send_from_directory(Config.FRONTEND_DIR, "cart.html")

@app.route("/checkout")
def page_checkout():
    return send_from_directory(Config.FRONTEND_DIR, "checkout.html")

@app.route("/receipt")
@app.route("/receipt/<int:order_id>")
def page_receipt(order_id=None):
    return send_from_directory(Config.FRONTEND_DIR, "receipt.html")

@app.route("/orders")
def page_orders():
    return send_from_directory(Config.FRONTEND_DIR, "orders.html")

@app.route("/orders/<int:order_id>")
def page_order_detail(order_id):
    return send_from_directory(Config.FRONTEND_DIR, "order-details.html")

@app.route("/showcase")
def page_showcase():
    return send_from_directory(Config.FRONTEND_DIR, "showcase.html")

@app.route("/demo")
def page_demo():
    return send_from_directory(Config.FRONTEND_DIR, "demo.html")

@app.route("/profile")
def page_profile():
    return send_from_directory(Config.FRONTEND_DIR, "profile.html")

@app.route("/manifest.json")
def pwa_manifest():
    return send_from_directory(Config.FRONTEND_DIR, "manifest.json", mimetype="application/manifest+json")

@app.route("/sw.js")
def pwa_service_worker():
    return send_from_directory(Config.FRONTEND_DIR, "sw.js", mimetype="application/javascript")

# ----------------- ADMIN PAGE ROUTES -----------------

def _require_admin_page():
    adm_id = session.get("admin_user_id")
    if not adm_id:
        return redirect("/admin/login")
    adm_email = (session.get("admin_email") or "").strip().lower()
    allowed_admins = [e.strip().lower() for e in Config.ADMIN_EMAILS]
    if adm_email not in allowed_admins:
        return redirect("/admin/login")
    return None

@app.route("/admin")
@app.route("/admin/")
@app.route("/admin/dashboard")
def page_admin_dashboard():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-dashboard.html")

@app.route("/admin/login")
def page_admin_login():
    if session.get("admin_user_id"):
        adm_email = (session.get("admin_email") or "").strip().lower()
        allowed_admins = [e.strip().lower() for e in Config.ADMIN_EMAILS]
        if adm_email in allowed_admins:
            return redirect("/admin")
    return send_from_directory(Config.FRONTEND_DIR, "admin-login.html")

@app.route("/admin/scanner")
def page_admin_scanner():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-scanner.html")

@app.route("/admin/orders")
def page_admin_orders():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-orders.html")

@app.route("/admin/canteens")
def page_admin_canteens():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-canteens.html")

@app.route("/admin/menu")
@app.route("/admin/products")
def page_admin_products():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-products.html")

@app.route("/admin/inventory")
def page_admin_inventory():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-inventory.html")

@app.route("/admin/payments")
def page_admin_payments():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-payments.html")

@app.route("/admin/reports")
def page_admin_reports():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-reports.html")

@app.route("/admin/students")
def page_admin_students():
    redirect_resp = _require_admin_page()
    if redirect_resp:
        return redirect_resp
    return send_from_directory(Config.FRONTEND_DIR, "admin-students.html")

# Initialize database tables & seed data on launch
try:
    init_db()
except Exception as e:
    print(f"Warning during init_db: {e}")

if __name__ == "__main__":
    print(f"Starting REC Canteen Connect Server on http://127.0.0.1:{Config.PORT}...")
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG, use_reloader=False)
