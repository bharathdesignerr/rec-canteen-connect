/**
 * REC Canteen Connect - Authentication & Session Manager
 * Dual-Session Architecture: Independent Student and Admin Sessions
 */

const Auth = {
  currentUser: null,
  currentStudentUser: null,
  currentAdminUser: null,
  isAdmin: false,
  hasAdminSession: false,

  isAdminPortal() {
    return window.location.pathname.startsWith('/admin');
  },

  async checkSession() {
    const isAdmin = this.isAdminPortal();
    const portalQuery = isAdmin ? 'admin' : 'student';

    try {
      const res = await API.get(`/api/auth/me?portal=${portalQuery}`);
      
      if (isAdmin) {
        if (res.authenticated && res.user && res.is_admin) {
          this.currentAdminUser = res.user;
          this.currentUser = res.user;
          this.isAdmin = true;
          this.updateAdminSidebarUI();
          return true;
        } else {
          this.currentAdminUser = null;
          this.currentUser = null;
          this.isAdmin = false;
          return false;
        }
      } else {
        if (res.authenticated && res.user) {
          this.currentStudentUser = res.user;
          this.currentUser = res.user;
          this.isAdmin = false; // Strictly false in student portal
          this.hasAdminSession = Boolean(res.has_admin_session);
          this.updateHeaderUI();
          return true;
        } else {
          this.currentStudentUser = null;
          this.currentUser = null;
          this.isAdmin = false;
          this.hasAdminSession = Boolean(res.has_admin_session);
          this.updateHeaderUI();
          return false;
        }
      }
    } catch (e) {
      console.warn('Session check failed:', e);
      if (isAdmin) {
        this.currentAdminUser = null;
        this.currentUser = null;
        this.isAdmin = false;
      } else {
        this.currentStudentUser = null;
        this.currentUser = null;
        this.isAdmin = false;
        this.updateHeaderUI();
      }
      return false;
    }
  },

  updateHeaderUI() {
    const authActions = document.getElementById('header-auth-actions');
    if (!authActions) return;

    // Student pages strictly render student navigation - never admin sidebar or admin panel controls
    const student = this.currentStudentUser;

    if (student) {
      const firstName = (student.full_name || 'Student').split(' ')[0];
      authActions.innerHTML = `
        <div style="display:flex; align-items:center; gap:12px;">
          <a href="/profile" class="btn btn-secondary btn-sm" style="display:flex; align-items:center; gap:6px;">
            👤 <span>${firstName}</span>
          </a>
          <button onclick="Auth.logout()" class="btn btn-outline btn-sm">
            Logout
          </button>
        </div>
      `;
    } else {
      authActions.innerHTML = `
        <div style="display:flex; align-items:center; gap:8px;">
          <a href="/login" class="btn btn-outline btn-sm">Login</a>
          <a href="/register" class="btn btn-primary btn-sm">Register</a>
        </div>
      `;
    }
  },

  updateAdminSidebarUI() {
    const nameEl = document.getElementById('sidebar-admin-name');
    const emailEl = document.getElementById('sidebar-admin-email');
    if (this.currentAdminUser) {
      if (nameEl) nameEl.textContent = this.currentAdminUser.full_name;
      if (emailEl) emailEl.textContent = this.currentAdminUser.email;
    }
  },

  async login(email, password, adminMode = false) {
    try {
      const res = await API.post('/api/auth/login', {
        email,
        password,
        admin_mode: adminMode
      });

      if (res.success) {
        if (adminMode) {
          this.currentAdminUser = res.user;
          this.isAdmin = true;
          showToast(res.message || 'Administrator authenticated successfully.', 'success');
          setTimeout(() => {
            window.location.href = res.redirect_url || '/admin';
          }, 400);
        } else {
          this.currentStudentUser = res.user;
          this.currentUser = res.user;
          this.isAdmin = false;
          showToast(res.message || 'Login successful!', 'success');
          setTimeout(() => {
            window.location.href = res.redirect_url || '/';
          }, 400);
        }
      }
    } catch (err) {
      showToast(err.message || 'Login failed. Please check your credentials.', 'error');
    }
  },

  async register(formData) {
    try {
      const res = await API.post('/api/auth/register', formData);
      if (res.success) {
        this.currentStudentUser = res.user;
        this.currentUser = res.user;
        this.isAdmin = false;
        showToast('Registration successful! Welcome to REC Canteen Connect.', 'success');
        setTimeout(() => {
          window.location.href = '/';
        }, 800);
      }
    } catch (err) {
      showToast(err.message || 'Registration failed.', 'error');
    }
  },

  async logout() {
    const isAdmin = this.isAdminPortal();
    const portal = isAdmin ? 'admin' : 'student';

    try {
      await API.post(`/api/auth/logout?portal=${portal}`);
      if (isAdmin) {
        this.currentAdminUser = null;
        this.isAdmin = false;
        showToast('Admin session logged out successfully.', 'info');
        setTimeout(() => {
          window.location.href = '/admin/login';
        }, 400);
      } else {
        this.currentStudentUser = null;
        this.currentUser = null;
        this.isAdmin = false;
        showToast('Student logged out successfully.', 'info');
        setTimeout(() => {
          window.location.href = '/';
        }, 400);
      }
    } catch (e) {
      window.location.href = isAdmin ? '/admin/login' : '/';
    }
  }
};

// Auto-check session on DOM loaded
document.addEventListener('DOMContentLoaded', () => {
  Auth.checkSession();
});
