/**
 * REC Canteen Connect - Faculty Presentation Demo Controller
 * Rajalakshmi Engineering College (REC), Chennai
 * 
 * Manages isolated faculty demo ordering, lifecycle stage advances,
 * and safe demo data reset without touching production records.
 */

const DemoApp = {
  activeDemoOrderId: null,
  isMinimized: true,

  init() {
    this.injectDemoBar();
    this.checkForDemoOrder();
  },

  injectDemoBar() {
    // Only inject if explicitly on /demo or if URL contains ?demo=true
    const urlParams = new URLSearchParams(window.location.search);
    const isDemoPage = window.location.pathname.includes('/demo');
    const hasDemoParam = urlParams.get('demo') === 'true';
    if (!isDemoPage && !hasDemoParam) return;

    // Check if bar already exists
    if (document.getElementById('faculty-demo-bar')) return;

    const bar = document.createElement('div');
    bar.id = 'faculty-demo-bar';
    bar.className = 'faculty-demo-bar';
    bar.innerHTML = `
      <div class="demo-bar-inner">
        <div class="demo-bar-badge" onclick="DemoApp.toggleBar()">
          <span class="demo-pulse-dot"></span>
          <span>🎓 Faculty Demo Mode</span>
          <span id="demo-bar-toggle-icon" style="font-size:0.75rem;margin-left:4px;">▲</span>
        </div>
        
        <div class="demo-bar-actions" id="demo-bar-actions" style="display:none;">
          <button type="button" onclick="DemoApp.quickFillCart()" class="demo-btn" title="Quickly add 2 signature dishes to cart">
            🛒 1. Quick Fill Cart
          </button>
          <button type="button" onclick="DemoApp.placeDemoOrder()" class="demo-btn demo-btn-gold" title="Create isolated zero-payment demo order">
            ⚡ 2. Place Demo Order
          </button>
          <button type="button" id="demo-advance-btn" onclick="DemoApp.advanceCurrentOrder()" class="demo-btn demo-btn-purple" title="Advance order: Placed (Confirmed) → Verified at Counter → Collected">
            ⏩ 3. Advance Status
          </button>
          <a href="/admin/scanner" target="_blank" class="demo-btn demo-btn-secondary" title="Open QR verification console in new tab">
            📷 4. Admin Scanner
          </a>
          <button type="button" onclick="DemoApp.resetDemo()" class="demo-btn demo-btn-danger" title="Cleanly delete demo orders (leaves real orders untouched)">
            🔄 Reset Demo
          </button>
        </div>
      </div>
    `;

    document.body.appendChild(bar);
  },

  toggleBar() {
    this.isMinimized = !this.isMinimized;
    const actions = document.getElementById('demo-bar-actions');
    const icon = document.getElementById('demo-bar-toggle-icon');
    if (actions) actions.style.display = this.isMinimized ? 'none' : 'flex';
    if (icon) icon.textContent = this.isMinimized ? '▲' : '▼';
  },

  async quickFillCart() {
    try {
      showToast('Populating cart with signature items...', 'info');
      // Add Classic Mint Mojito (ID 1) & Loaded Cheese Fries (ID 17) from Black Bug
      if (typeof Cart !== 'undefined') {
        await Cart.addItem(1, 1);
        await Cart.addItem(17, 1);
        showToast('Added 2 Black Bug items to cart! Open cart or click "Place Demo Order".', 'success');
        if (typeof Cart.openDrawer === 'function') {
          Cart.openDrawer();
        }
      }
    } catch (e) {
      showToast(e.message || 'Cart population error', 'error');
    }
  },

  async placeDemoOrder() {
    try {
      showToast('Creating faculty evaluation demo order...', 'info');
      const cart = (typeof Cart !== 'undefined') ? Cart.data : { items: [] };
      const payload = {};
      if (cart.items && cart.items.length > 0) {
        payload.canteen_id = cart.canteen_id;
        payload.items = cart.items.map(i => ({
          product_id: i.product_id || i.id,
          quantity: i.quantity
        }));
      }
      const res = await API.post('/api/demo/checkout', payload);
      if (res.success && res.order) {
        if (typeof Cart !== 'undefined') {
          await Cart.clear();
        }
        this.activeDemoOrderId = res.order.id;
        localStorage.setItem('rec_active_demo_order', res.order.id);
        showToast(`Demo Order #${res.order.order_number} placed! Token: ${res.token}`, 'success');
        
        // Redirect to order details to show live token & QR
        setTimeout(() => {
          window.location.href = `/orders/${res.order.id}`;
        }, 800);
      }
    } catch (e) {
      showToast(e.message || 'Demo checkout failed', 'error');
    }
  },

  async advanceCurrentOrder() {
    let orderId = this.activeDemoOrderId || localStorage.getItem('rec_active_demo_order');
    
    // Check if we are currently on order-details page
    const pathParts = window.location.pathname.split('/');
    if (pathParts[1] === 'orders' && pathParts[2] && !isNaN(pathParts[2])) {
      orderId = parseInt(pathParts[2]);
    }

    if (!orderId) {
      showToast('No active demo order found. Click "Place Demo Order" first.', 'warning');
      return;
    }

    try {
      const res = await API.post(`/api/demo/advance-status/${orderId}`, {});
      if (res.success) {
        showToast(`Order status advanced: ⏩ ${res.order_status}`, 'success');
        // If on order details page, refresh order state
        if (typeof StudentApp !== 'undefined' && StudentApp.loadOrderDetail) {
          StudentApp.loadOrderDetail(orderId);
        } else {
          setTimeout(() => window.location.reload(), 600);
        }
      }
    } catch (e) {
      showToast(e.message || 'Failed to advance status', 'error');
    }
  },

  async resetDemo() {
    if (!confirm('Reset faculty demo data? Real orders, users, and inventory will be preserved.')) {
      return;
    }

    try {
      const res = await API.post('/api/demo/reset', {});
      if (res.success) {
        this.activeDemoOrderId = null;
        localStorage.removeItem('rec_active_demo_order');
        showToast(`Demo data reset cleanly. Removed ${res.deleted_count} demo records.`, 'success');
        setTimeout(() => {
          window.location.href = '/canteens';
        }, 1000);
      }
    } catch (e) {
      showToast(e.message || 'Demo reset error', 'error');
    }
  },

  checkForDemoOrder() {
    const saved = localStorage.getItem('rec_active_demo_order');
    if (saved) {
      this.activeDemoOrderId = parseInt(saved);
    }
  }
};

document.addEventListener('DOMContentLoaded', () => {
  DemoApp.init();
});
