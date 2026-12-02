import os
from flask.sessions import SecureCookieSessionInterface, SessionMixin

class RecSession(dict, SessionMixin):
    """Custom Session dictionary that tracks modification state for dual-cookie saving."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.modified = False
        self.accessed = False

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        self.modified = True

    def __delitem__(self, key):
        super().__delitem__(key)
        self.modified = True

    def pop(self, key, default=None):
        self.modified = True
        return super().pop(key, default)

    def clear(self):
        self.modified = True
        super().clear()

    def update(self, *args, **kwargs):
        self.modified = True
        super().update(*args, **kwargs)


class DualCookieSessionInterface(SecureCookieSessionInterface):
    """
    Dual-Cookie Session Interface for REC Canteen Connect.
    Guarantees absolute separation between the Student Portal and Admin Portal.

    1. 'rec_student_session' (Cookie): Contains student authentication state.
    2. 'rec_admin_session'   (Cookie): Contains admin authentication state.

    Logging into the admin portal NEVER overwrites or alters student session.
    Logging out of the admin portal NEVER affects student session.
    Logging out of the student portal NEVER affects admin session.
    """
    STUDENT_COOKIE = "rec_student_session"
    ADMIN_COOKIE = "rec_admin_session"
    LEGACY_COOKIE = "session"

    def open_session(self, app, request):
        s = self.get_signing_serializer(app)
        if s is None:
            return RecSession()

        max_age = int(app.permanent_session_lifetime.total_seconds())
        combined_data = {}

        # 1. Decode Student Session Cookie
        student_val = request.cookies.get(self.STUDENT_COOKIE) or request.cookies.get(self.LEGACY_COOKIE)
        if student_val:
            try:
                stu_data = s.loads(student_val, max_age=max_age)
                if isinstance(stu_data, dict):
                    # Populate student keys
                    for k, v in stu_data.items():
                        combined_data[k] = v
                    # Ensure backward compatibility aliases
                    if "student_user_id" in stu_data and "user_id" not in stu_data:
                        combined_data["user_id"] = stu_data["student_user_id"]
                    if "student_email" in stu_data and "user_email" not in stu_data:
                        combined_data["user_email"] = stu_data["student_email"]
                    if "student_name" in stu_data and "user_name" not in stu_data:
                        combined_data["user_name"] = stu_data["student_name"]
            except Exception:
                pass

        # 2. Decode Admin Session Cookie
        admin_val = request.cookies.get(self.ADMIN_COOKIE)
        if admin_val:
            try:
                adm_data = s.loads(admin_val, max_age=max_age)
                if isinstance(adm_data, dict):
                    for k, v in adm_data.items():
                        combined_data[k] = v
                    combined_data["is_admin"] = True
            except Exception:
                pass

        return RecSession(combined_data)

    def save_session(self, app, session, response):
        s = self.get_signing_serializer(app)
        if s is None:
            return

        domain = self.get_cookie_domain(app)
        path = self.get_cookie_path(app)
        httponly = self.get_cookie_httponly(app)
        secure = self.get_cookie_secure(app)
        samesite = self.get_cookie_samesite(app)
        max_age = int(app.permanent_session_lifetime.total_seconds())

        # ----------------- 1. Student Session Payload -----------------
        student_payload = {}
        stu_id = session.get("student_user_id") or session.get("user_id")
        if stu_id:
            student_payload["student_user_id"] = stu_id
            student_payload["user_id"] = stu_id
            student_payload["student_email"] = session.get("student_email") or session.get("user_email")
            student_payload["student_name"] = session.get("student_name") or session.get("user_name")
            student_payload["student_roles"] = session.get("student_roles") or session.get("roles", ["student"])

        if student_payload:
            student_cookie_data = s.dumps(student_payload)
            response.set_cookie(
                self.STUDENT_COOKIE,
                student_cookie_data,
                max_age=max_age,
                path=path,
                domain=domain,
                secure=secure,
                httponly=httponly,
                samesite=samesite
            )
        else:
            response.delete_cookie(self.STUDENT_COOKIE, path=path, domain=domain)
            response.delete_cookie(self.LEGACY_COOKIE, path=path, domain=domain)

        # ----------------- 2. Admin Session Payload -----------------
        admin_payload = {}
        adm_id = session.get("admin_user_id")
        if adm_id:
            admin_payload["admin_user_id"] = adm_id
            admin_payload["admin_email"] = session.get("admin_email")
            admin_payload["admin_name"] = session.get("admin_name")
            admin_payload["admin_roles"] = session.get("admin_roles", ["admin"])
            admin_payload["is_admin"] = True

        if admin_payload:
            admin_cookie_data = s.dumps(admin_payload)
            response.set_cookie(
                self.ADMIN_COOKIE,
                admin_cookie_data,
                max_age=max_age,
                path=path,
                domain=domain,
                secure=secure,
                httponly=httponly,
                samesite=samesite
            )
        else:
            response.delete_cookie(self.ADMIN_COOKIE, path=path, domain=domain)
