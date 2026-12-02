from functools import wraps
from flask import session, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

from backend.config import Config
from backend.database import db_session
from backend.models import User, AuditLog

def hash_password(password: str) -> str:
    return generate_password_hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return check_password_hash(hashed_password, plain_password)

def get_current_student_id():
    """Returns the authenticated student user ID, or None if unauthenticated."""
    return session.get("student_user_id") or session.get("user_id")

def get_current_admin_id():
    """Returns the authenticated admin user ID, or None if unauthenticated."""
    return session.get("admin_user_id")

def get_current_student():
    """Returns the User model for the currently authenticated student."""
    stu_id = get_current_student_id()
    if not stu_id:
        return None
    s = db_session()
    return s.query(User).filter_by(id=stu_id, is_active=True).first()

def get_current_admin():
    """Returns the User model for the currently authenticated admin if valid and allowlisted."""
    adm_id = get_current_admin_id()
    if not adm_id:
        return None
    s = db_session()
    user = s.query(User).filter_by(id=adm_id, is_active=True).first()
    if not user:
        return None
    user_email = user.email.strip().lower()
    allowed_admins = [e.strip().lower() for e in Config.ADMIN_EMAILS]
    if user_email not in allowed_admins or not user.has_role("admin"):
        return None
    return user

def get_current_user():
    """Generic fallback helper: returns student if present, else admin."""
    return get_current_student() or get_current_admin()

def clear_student_session():
    """Clears all student-specific session state while preserving any active admin session."""
    for key in ("student_user_id", "student_email", "student_name", "student_roles", "user_id", "user_email", "user_name", "roles"):
        session.pop(key, None)

def clear_admin_session():
    """Clears all admin-specific session state while preserving any active student session."""
    for key in ("admin_user_id", "admin_email", "admin_name", "admin_roles", "is_admin"):
        session.pop(key, None)

def login_required(f):
    """Protects student endpoints: requires an active student session."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        stu_id = get_current_student_id()
        if not stu_id:
            return jsonify({
                "success": False,
                "error": "Authentication required. Please log in to your student account."
            }), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """
    Protects administrative endpoints:
    - If admin session is present: validates allowlist and admin role.
    - If student session is present but no admin session: returns 403 Forbidden.
    - If no session is present: returns 401 Unauthorized.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        adm_id = get_current_admin_id()
        stu_id = get_current_student_id()

        # 1. Admin session present
        if adm_id:
            s = db_session()
            user = s.query(User).filter_by(id=adm_id, is_active=True).first()
            if not user:
                return jsonify({"success": False, "error": "Admin account not found or disabled."}), 401

            user_email = user.email.strip().lower()
            allowed_admins = [e.strip().lower() for e in Config.ADMIN_EMAILS]

            if user_email not in allowed_admins or not user.has_role("admin"):
                log_audit(
                    action="UNAUTHORIZED_ADMIN_ACCESS_ATTEMPT",
                    entity_type="SECURITY",
                    entity_id=str(user.id),
                    details=f"Email {user.email} attempted to access privileged route {request.path}",
                    user_email=user.email
                )
                return jsonify({
                    "success": False,
                    "error": "Access Denied: Only authorized Rajalakshmi Engineering College administrators can access this area."
                }), 403

            return f(*args, **kwargs)

        # 2. Student session present (non-admin attempting to access admin route)
        if stu_id:
            s = db_session()
            user = s.query(User).filter_by(id=stu_id, is_active=True).first()
            user_email = user.email if user else "student"
            log_audit(
                action="UNAUTHORIZED_ADMIN_ACCESS_ATTEMPT",
                entity_type="SECURITY",
                entity_id=str(stu_id),
                details=f"Student {user_email} attempted to access privileged route {request.path}",
                user_email=user_email
            )
            return jsonify({
                "success": False,
                "error": "Access Denied: Only authorized Rajalakshmi Engineering College administrators can access this area."
            }), 403

        # 3. Neither admin nor student session present
        return jsonify({
            "success": False,
            "error": "Admin authentication required. Please log in to the Admin Portal."
        }), 401

    return decorated_function

def log_audit(action, entity_type=None, entity_id=None, details=None, user_email=None):
    s = db_session()
    try:
        if not user_email:
            user_email = session.get("admin_email") or session.get("student_email") or session.get("user_email", "system")
        client_ip = request.remote_addr if request else "127.0.0.1"
        log = AuditLog(
            user_email=user_email,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id else None,
            details=details,
            ip_address=client_ip
        )
        s.add(log)
        s.commit()
    except Exception:
        s.rollback()
