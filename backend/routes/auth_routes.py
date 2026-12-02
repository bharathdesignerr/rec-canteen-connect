from flask import Blueprint, request, jsonify, session
import datetime
from backend.config import Config
from backend.database import db_session
from backend.models import User, Role
from backend.auth import (
    hash_password, verify_password, login_required, admin_required, log_audit,
    get_current_student_id, get_current_admin_id, get_current_student, get_current_admin,
    clear_student_session, clear_admin_session
)

auth_bp = Blueprint("auth_bp", __name__)

REC_DEPARTMENTS = [
    "Computer Science & Engineering (CSE)",
    "Computer Science & Design (CSD)",
    "Information Technology (IT)",
    "Artificial Intelligence & Data Science (AI & DS)",
    "Artificial Intelligence & Machine Learning (AI & ML)",
    "Electronics & Communication Engineering (ECE)",
    "Electrical & Electronics Engineering (EEE)",
    "Mechanical Engineering (MECH)",
    "Civil Engineering (CIVIL)",
    "Biotechnology (BT)",
    "Biomedical Engineering (BME)",
    "Mechatronics Engineering (MCT)",
    "Automobile Engineering (AUTO)",
    "Aeronautical Engineering (AERO)",
    "Chemical Engineering (CHEM)",
    "Food Technology (FT)",
    "Cyber Security (CS)",
    "Master of Business Administration (MBA)",
    "Master of Computer Applications (MCA)"
]

ACADEMIC_YEARS = [
    "1st Year (Semester 1 & 2)",
    "2nd Year (Semester 3 & 4)",
    "3rd Year (Semester 5 & 6)",
    "4th Year (Semester 7 & 8)"
]

@auth_bp.route("/api/auth/registration-options", methods=["GET"])
def registration_options():
    """Provides dynamic registration dropdown options for departments, batches, and academic years."""
    current_year = datetime.datetime.now().year
    batches = [str(y) for y in range(current_year - 4, current_year + 5)]
    
    return jsonify({
        "success": True,
        "departments": REC_DEPARTMENTS,
        "batches": batches,
        "academic_years": ACADEMIC_YEARS
    })

@auth_bp.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()
    phone = data.get("phone", "").strip()
    student_id = data.get("student_id", "").strip()
    department = data.get("department", "").strip()
    batch = str(data.get("batch", "2025")).strip()
    year = data.get("year", "1st Year (Semester 1 & 2)").strip()

    if not full_name or not email or not password:
        return jsonify({"success": False, "error": "Full Name, College Email, and Password are required."}), 400

    if not student_id:
        return jsonify({"success": False, "error": "College Roll / Registration Number is required."}), 400

    if not department:
        return jsonify({"success": False, "error": "Please select your college Department."}), 400

    if len(password) < 6:
        return jsonify({"success": False, "error": "Password must be at least 6 characters long."}), 400

    s = db_session()
    try:
        existing = s.query(User).filter_by(email=email).first()
        if existing:
            return jsonify({"success": False, "error": "An account with this college email already exists."}), 400

        user = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            phone=phone,
            student_id=student_id,
            department=department,
            batch=batch,
            year=year,
            is_active=True
        )
        s.add(user)
        s.flush()

        student_role = s.query(Role).filter_by(name="student").first()
        if student_role:
            user.roles.append(student_role)

        s.commit()

        # Log into Student session - NEVER alters admin session
        session["student_user_id"] = user.id
        session["student_email"] = user.email
        session["student_name"] = user.full_name
        session["student_roles"] = ["student"]
        session["user_id"] = user.id
        session["user_email"] = user.email
        session["user_name"] = user.full_name
        session["roles"] = ["student"]

        log_audit("STUDENT_REGISTER", "USER", user.id, f"Registered student {user.email}", user.email)

        return jsonify({
            "success": True,
            "message": "Registration successful! Welcome to REC Canteen Connect.",
            "user": user.to_dict(),
            "portal": "student"
        }), 201

    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Registration error: {str(e)}"}), 500


@auth_bp.route("/api/auth/login", methods=["POST"])
def login():
    """
    Unified or role-specific login handler.
    If 'admin_mode' is True: Authenticates administrator and stores strictly into admin session.
    If 'admin_mode' is False: Authenticates student and stores strictly into student session.
    Student and Admin identities never overwrite or collide with each other.
    """
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()
    admin_login_requested = bool(data.get("admin_mode", False) or request.args.get("admin", False))

    if not email or not password:
        return jsonify({"success": False, "error": "Email and password are required."}), 400

    s = db_session()
    try:
        user = s.query(User).filter_by(email=email, is_active=True).first()
        if not user or not verify_password(password, user.password_hash):
            log_audit("LOGIN_FAILED", "USER", None, f"Failed login attempt for {email}", email)
            return jsonify({"success": False, "error": "Invalid email or password."}), 401

        is_admin = user.has_role("admin")
        is_allowlisted = email in [adm.lower() for adm in Config.ADMIN_EMAILS]

        # ----------------- ADMIN LOGIN FLOW -----------------
        if admin_login_requested:
            if not is_admin or not is_allowlisted:
                log_audit("UNAUTHORIZED_ADMIN_LOGIN", "USER", user.id, f"Denied admin portal login for {email}", email)
                return jsonify({
                    "success": False,
                    "error": "Access Denied: Only designated administrators may access the Admin Portal."
                }), 403

            # Strictly populate admin session namespace - student session remains untouched
            session["admin_user_id"] = user.id
            session["admin_email"] = user.email
            session["admin_name"] = user.full_name
            session["admin_roles"] = [r.name for r in user.roles]
            session["is_admin"] = True

            log_audit("ADMIN_LOGIN_SUCCESS", "USER", user.id, f"Administrator {email} authenticated", email)

            return jsonify({
                "success": True,
                "message": f"Administrator authentication successful. Welcome, {user.full_name}.",
                "user": user.to_dict(),
                "is_admin": True,
                "portal": "admin",
                "redirect_url": "/admin"
            })

        # ----------------- STUDENT LOGIN FLOW -----------------
        # Strictly populate student session namespace - admin session remains untouched
        session["student_user_id"] = user.id
        session["student_email"] = user.email
        session["student_name"] = user.full_name
        session["student_roles"] = [r.name for r in user.roles]
        session["user_id"] = user.id
        session["user_email"] = user.email
        session["user_name"] = user.full_name
        session["roles"] = [r.name for r in user.roles]

        has_admin_rights = is_admin and is_allowlisted

        log_audit("STUDENT_LOGIN_SUCCESS", "USER", user.id, f"Student {email} logged in", email)

        return jsonify({
            "success": True,
            "message": f"Login successful. Welcome back, {user.full_name}.",
            "user": user.to_dict(),
            "is_admin": False,
            "portal": "student",
            "redirect_url": "/"
        })

    except Exception as e:
        return jsonify({"success": False, "error": f"Login error: {str(e)}"}), 500


@auth_bp.route("/api/admin/auth/login", methods=["POST"])
def admin_login():
    """Dedicated endpoint for Admin Portal login."""
    data = request.get_json() or {}
    data["admin_mode"] = True
    return login()


@auth_bp.route("/api/auth/logout", methods=["POST", "GET"])
def logout():
    """
    Portal-aware logout:
    - If portal == 'admin' (or request from /admin): Only clears the admin session. Student stays logged in.
    - If portal == 'student' (or default): Only clears the student session. Admin stays logged in.
    - If portal == 'all': Clears both sessions.
    """
    portal = request.args.get("portal") or (request.get_json(silent=True) or {}).get("portal")
    if not portal:
        if request.referrer and "/admin" in request.referrer:
            portal = "admin"
        else:
            portal = "student"

    if portal == "admin":
        adm_email = session.get("admin_email")
        clear_admin_session()
        log_audit("ADMIN_LOGOUT", "USER", None, f"Admin {adm_email} logged out", adm_email)
        return jsonify({
            "success": True,
            "portal": "admin",
            "message": "Admin session logged out successfully."
        })
    elif portal == "all":
        clear_student_session()
        clear_admin_session()
        session.clear()
        return jsonify({
            "success": True,
            "portal": "all",
            "message": "All sessions logged out."
        })
    else:
        stu_email = session.get("student_email") or session.get("user_email")
        clear_student_session()
        log_audit("STUDENT_LOGOUT", "USER", None, f"Student {stu_email} logged out", stu_email)
        return jsonify({
            "success": True,
            "portal": "student",
            "message": "Student session logged out successfully."
        })


@auth_bp.route("/api/admin/auth/logout", methods=["POST", "GET"])
def admin_logout():
    """Dedicated endpoint to log out only the admin session."""
    adm_email = session.get("admin_email")
    clear_admin_session()
    log_audit("ADMIN_LOGOUT", "USER", None, f"Admin {adm_email} logged out", adm_email)
    return jsonify({
        "success": True,
        "portal": "admin",
        "message": "Admin session logged out successfully."
    })


@auth_bp.route("/api/student/auth/logout", methods=["POST", "GET"])
def student_logout():
    """Dedicated endpoint to log out only the student session."""
    stu_email = session.get("student_email") or session.get("user_email")
    clear_student_session()
    log_audit("STUDENT_LOGOUT", "USER", None, f"Student {stu_email} logged out", stu_email)
    return jsonify({
        "success": True,
        "portal": "student",
        "message": "Student session logged out successfully."
    })


@auth_bp.route("/api/auth/me", methods=["GET"])
def get_me():
    """
    Returns the authenticated user for the requested portal ('student' or 'admin').
    Prevents cross-portal identity leakage.
    """
    portal = request.args.get("portal")
    if not portal:
        if request.referrer and "/admin" in request.referrer:
            portal = "admin"
        else:
            portal = "student"

    s = db_session()

    # 1. Admin Portal check
    if portal == "admin":
        adm_id = session.get("admin_user_id")
        if not adm_id:
            return jsonify({
                "authenticated": False,
                "portal": "admin",
                "user": None,
                "is_admin": False
            })

        user = s.query(User).filter_by(id=adm_id, is_active=True).first()
        if not user or not user.has_role("admin") or user.email.lower() not in [adm.lower() for adm in Config.ADMIN_EMAILS]:
            clear_admin_session()
            return jsonify({
                "authenticated": False,
                "portal": "admin",
                "user": None,
                "is_admin": False
            })

        return jsonify({
            "authenticated": True,
            "portal": "admin",
            "user": user.to_dict(),
            "is_admin": True
        })

    # 2. Student Portal check (default)
    stu_id = session.get("student_user_id") or session.get("user_id")
    has_admin_session = bool(session.get("admin_user_id"))

    if not stu_id:
        return jsonify({
            "authenticated": False,
            "portal": "student",
            "user": None,
            "is_admin": False,
            "has_admin_session": has_admin_session
        })

    user = s.query(User).filter_by(id=stu_id, is_active=True).first()
    if not user:
        clear_student_session()
        return jsonify({
            "authenticated": False,
            "portal": "student",
            "user": None,
            "is_admin": False,
            "has_admin_session": has_admin_session
        })

    is_admin = user.has_role("admin") and (user.email.lower() in [adm.lower() for adm in Config.ADMIN_EMAILS])

    return jsonify({
        "authenticated": True,
        "portal": "student",
        "user": user.to_dict(),
        "is_admin": False,
        "has_admin_session": has_admin_session
    })


@auth_bp.route("/api/admin/auth/me", methods=["GET"])
@auth_bp.route("/api/admin/me", methods=["GET"])
def get_admin_me():
    """Dedicated endpoint that always returns the admin session profile."""
    adm_id = session.get("admin_user_id")
    if not adm_id:
        return jsonify({
            "authenticated": False,
            "portal": "admin",
            "user": None,
            "is_admin": False
        }), 401

    s = db_session()
    user = s.query(User).filter_by(id=adm_id, is_active=True).first()
    if not user or not user.has_role("admin") or user.email.lower() not in [adm.lower() for adm in Config.ADMIN_EMAILS]:
        clear_admin_session()
        return jsonify({
            "authenticated": False,
            "portal": "admin",
            "user": None,
            "is_admin": False
        }), 401

    return jsonify({
        "authenticated": True,
        "portal": "admin",
        "user": user.to_dict(),
        "is_admin": True
    })
