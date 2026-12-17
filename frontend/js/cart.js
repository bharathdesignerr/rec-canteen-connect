/**
 * REC Canteen Connect - Animated Shopping Cart & Drawer
 * Persistent across sessions via localStorage & synchronized with backend APIs
 */

const Cart = {
  STORAGE_KEY: 'rec_canteen_cart',
  FALLBACK_IMAGE: '/images/food/default.jpg',
  _productCache: {},

  data: {
    canteen_id: null,
    canteen_name: null,
    total_items: 0,
    subtotal: 0,
    grand_total: 0,
    items: []
  },

  isFallbackImage(url) {
    if (!url || typeof url !== 'string') return true;
    const trimmed = url.trim().toLowerCase();
    return !trimmed || trimmed === 'null' || trimmed === 'undefined' || trimmed === 'none' || trimmed.endsWith('/images/food/default.jpg') || trimmed === 'default.jpg';
  },

  resolveImageUrl(source) {
    let raw = '';
    if (source && typeof source === 'object') {
      raw = source.image_url || source.image_path || source.image || source.img || source.thumbnail || '';
    } else if (typeof source === 'string') {
      raw = source;
    }

    raw = String(raw || '').trim().replace(/\\/g, '/');
    if (!raw || raw.toLowerCase() === 'null' || raw.toLowerCase() === 'undefined' || raw.toLowerCase() === 'none') {
      return this.FALLBACK_IMAGE;
    }

    if (/^(https?:\/\/|data:)/i.test(raw)) {
      return raw;
    }

    if (raw.startsWith('./')) {
      raw = raw.slice(2);
    }
    if (raw.startsWith('frontend/')) {
      raw = raw.slice('frontend/'.length);
    } else if (raw.startsWith('/frontend/')) {
      raw = raw.slice('/frontend/'.length);
    }

    return raw.startsWith('/') ? raw : `/${raw}`;
  },

  async lookupProduct(prodId) {
    const id = parseInt(prodId);
    if (!id) return null;

    if (this._productCache[id]) {
      return this._productCache[id];
    }

    let found = null;
    if (typeof StudentApp !== 'undefined' && Array.isArray(StudentApp.allProducts)) {
      found = StudentApp.allProducts.find(p => p.id === id);
    }
    if (!found && typeof ShowcaseApp !== 'undefined' && Array.isArray(ShowcaseApp.products)) {
      found = ShowcaseApp.products.find(p => p.id === id);
    }
    if (!found && typeof API !== 'undefined') {
      try {
        const res = await API.get('/api/products/' + id);
        if (res && res.success && res.product) {
          found = res.product;
        }
      } catch (e) {
        try {
          const allRes = await API.get('/api/products');
          if (allRes && allRes.success && Array.isArray(allRes.products)) {
            allRes.products.forEach(p => { this._productCache[p.id] = p; });
            found = this._productCache[id] || null;
          }
        } catch (err2) {
          console.warn('Could not fetch product details for #' + id, err2);
        }
      }
    }

    if (found) {
      this._productCache[id] = found;
    }
    return found;
  },

  async hydrateMissingImages() {
    if (!this.data || !Array.isArray(this.data.items) || this.data.items.length === 0) return false;

    let changed = false;
    await Promise.all(this.data.items.map(async item => {
      const normalized = this.resolveImageUrl(item);
      if (item.image_url !== normalized) {
        item.image_url = normalized;
        changed = true;
      }

      const pid = parseInt(item.product_id || item.id);
      const needsHydration = this.isFallbackImage(item.image_url) || !item.name || item.name.startsWith('Product #');
      if (needsHydration && pid) {
        const prod = await this.lookupProduct(pid);
        if (prod) {
          const realImg = this.resolveImageUrl(prod);
          if (!this.isFallbackImage(realImg) && item.image_url !== realImg) {
            item.image_url = realImg;
            changed = true;
          }
          if ((!item.name || item.name.startsWith('Product #')) && prod.name) {
            item.name = prod.name;
            changed = true;
          }
          if ((!item.canteen_name || item.canteen_name === 'Campus Outlet') && prod.canteen_name) {
            item.canteen_name = prod.canteen_name;
            changed = true;
          }
          if (!item.canteen_id && prod.canteen_id) {
            item.canteen_id = prod.canteen_id;
            changed = true;
          }
        }
      }
    }));

    if (changed) {
      try {
        localStorage.setItem(this.STORAGE_KEY, JSON.stringify(this.data));
      } catch (e) {}
    }
    return changed;
  },

  recalculateTotals() {
    if (!this.data.items) this.data.items = [];
    
    let totalItems = 0;
    let subtotal = 0;
    const canteenNames = new Set();
    const canteenIds = new Set();

    this.data.items.forEach(item => {
      const qty = Math.max(1, parseInt(item.quantity) || 1);
      const price = parseFloat(item.price) || 0;
      item.quantity = qty;
      item.image_url = this.resolveImageUrl(item);
      item.subtotal = Math.round(price * qty * 100) / 100;
      totalItems += qty;
      subtotal += item.subtotal;

      if (item.canteen_name) canteenNames.add(item.canteen_name);
      if (item.canteen_id) canteenIds.add(item.canteen_id);
    });

    this.data.total_items = totalItems;
    this.data.subtotal = Math.round(subtotal * 100) / 100;
    this.data.grand_total = this.data.subtotal;

    if (canteenNames.size === 1) {
      this.data.canteen_name = Array.from(canteenNames)[0];
      this.data.canteen_id = Array.from(canteenIds)[0] || null;
    } else if (canteenNames.size > 1) {
      this.data.canteen_name = `Campus Canteens (${canteenNames.size} outlets)`;
      this.data.canteen_id = null;
    } else {
      this.data.canteen_name = null;
      this.data.canteen_id = null;
    }
  },

  saveCart() {
    this.recalculateTotals();
    try {
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify(this.data));
    } catch (e) {
      console.warn('Could not save cart to localStorage:', e);
    }
    this.updateBadge();
    this.renderDrawer();

    // Background sync to server cart so backend database matches frontend 100%
    if (typeof API !== 'undefined') {
      const payload = {
        canteen_id: this.data.canteen_id,
        items: (this.data.items || []).map(i => ({
          product_id: i.product_id || i.id,
          quantity: i.quantity
        }))
      };
      API.post('/api/cart/sync', payload).catch(() => {});
    }
  },

  async loadCart() {
    // 1. First load from localStorage for instant display
    try {
      const stored = localStorage.getItem(this.STORAGE_KEY);
      if (stored) {
        const parsed = JSON.parse(stored);
        if (parsed && Array.isArray(parsed.items) && parsed.items.length > 0) {
          this.data = parsed;
          this.recalculateTotals();
        }
      }
    } catch (e) {
      console.warn('Error reading cart from localStorage:', e);
    }

    // 2. Synchronize with backend database cart
    if (typeof API !== 'undefined') {
      try {
        if (!this.data.items || this.data.items.length === 0) {
          // If local cart is empty, retrieve active cart from backend
          const res = await API.get('/api/cart');
          if (res && res.success && res.cart && Array.isArray(res.cart.items) && res.cart.items.length > 0) {
            this.data = {
              canteen_id: res.cart.canteen_id,
              canteen_name: res.cart.canteen_name,
              total_items: res.cart.total_items,
              subtotal: res.cart.subtotal,
              grand_total: res.cart.grand_total,
              items: res.cart.items.map(ci => ({
                id: ci.product_id,
                product_id: ci.product_id,
                name: ci.name || ci.product_name,
                image_url: this.resolveImageUrl(ci),
                price: parseFloat(ci.price || ci.unit_price) || 0,
                quantity: ci.quantity,
                subtotal: ci.subtotal,
                canteen_id: ci.canteen_id || res.cart.canteen_id,
                canteen_name: ci.canteen_name || res.cart.canteen_name,
                stock_quantity: ci.stock || 50
              }))
            };
            this.recalculateTotals();
            try {
              localStorage.setItem(this.STORAGE_KEY, JSON.stringify(this.data));
            } catch (e) {}
          }
        } else {
          // Local cart has items -> sync to backend database
          const payload = {
            canteen_id: this.data.canteen_id,
            items: this.data.items.map(i => ({
              product_id: i.product_id || i.id,
              quantity: i.quantity
            }))
          };
          API.post('/api/cart/sync', payload).catch(() => {});
        }
      } catch (e) {
        // Unauthenticated or network issue — local cart persists seamlessly
      }
    }

    await this.hydrateMissingImages();
    this.recalculateTotals();
    this.updateBadge();
    this.renderDrawer();
    return this.data;
  },

  updateBadge() {
    const count = this.data.total_items || 0;
    const badgeEls = document.querySelectorAll('.cart-badge');
    badgeEls.forEach(el => {
      el.textContent = count;
      el.style.display = count > 0 ? 'inline-flex' : 'none';
      el.classList.add('badge-bounce');
      setTimeout(() => el.classList.remove('badge-bounce'), 400);
    });
  },

  /**
   * Universal item addition supporting both Product objects and numeric product IDs.
   */
  async addItem(productOrId, quantity = 1, sourceBtn = null) {
    if (!productOrId) return;

    let itemObj = null;

    if (typeof productOrId === 'object') {
      // Validate out of stock
      const stock = productOrId.stock_quantity ?? 50;
      if (stock <= 0 || productOrId.is_sold_out) {
        showToast(`Sorry, "${productOrId.name}" is currently out of stock.`, 'warning');
        return;
      }

      itemObj = {
        id: productOrId.id || productOrId.product_id,
        product_id: productOrId.id || productOrId.product_id,
        name: productOrId.name || 'Delicious Dish',
        image_url: this.resolveImageUrl(productOrId),
        price: parseFloat(productOrId.discount_price || productOrId.price) || 0,
        canteen_id: productOrId.canteen_id || null,
        canteen_name: productOrId.canteen_name || 'Campus Outlet',
        stock_quantity: stock
      };
    } else {
      // Numeric ID passed
      const prodId = parseInt(productOrId);
      // Check if item already exists in local cart with genuine product details & image
      const existing = this.data.items.find(i => i.id === prodId || i.product_id === prodId);
      if (existing && !this.isFallbackImage(existing.image_url) && existing.name && !existing.name.startsWith('Product #')) {
        itemObj = { ...existing, image_url: this.resolveImageUrl(existing) };
      } else {
        const found = await this.lookupProduct(prodId);

        if (found) {
          const stock = found.stock ?? found.stock_quantity ?? 50;
          if (stock <= 0 || found.is_sold_out) {
            showToast(`Sorry, "${found.name}" is currently out of stock.`, 'warning');
            return;
          }
          itemObj = {
            id: found.id,
            product_id: found.id,
            name: found.name,
            image_url: this.resolveImageUrl(found),
            price: parseFloat(found.discount_price || found.price) || 0,
            canteen_id: found.canteen_id || null,
            canteen_name: found.canteen_name || (found.canteen ? found.canteen.name : 'Campus Outlet'),
            stock_quantity: stock
          };
        } else if (existing) {
          itemObj = { ...existing, image_url: this.resolveImageUrl(existing) };
        } else {
          showToast(`Product #${prodId} is currently unavailable.`, 'warning');
          return;
        }
      }
    }

    // Check if product already exists in cart -> increase quantity
    const existingIndex = this.data.items.findIndex(
      i => (i.id === itemObj.id || i.product_id === itemObj.product_id)
    );

    const qtyToAdd = Math.max(1, parseInt(quantity) || 1);

    if (existingIndex > -1) {
      const existing = this.data.items[existingIndex];
      const newQty = existing.quantity + qtyToAdd;

      if (existing.stock_quantity && newQty > existing.stock_quantity) {
        showToast(`Cannot add more than available stock (${existing.stock_quantity} units).`, 'warning');
        return;
      }

      existing.quantity = newQty;
      existing.subtotal = Math.round(existing.quantity * existing.price * 100) / 100;
      if (itemObj.name && !itemObj.name.startsWith('Product #')) existing.name = itemObj.name;
      if (itemObj.image_url && !this.isFallbackImage(itemObj.image_url)) {
        existing.image_url = itemObj.image_url;
      } else if (!existing.image_url) {
        existing.image_url = this.resolveImageUrl(itemObj);
      }
      if (itemObj.canteen_name) existing.canteen_name = itemObj.canteen_name;
    } else {
      itemObj.quantity = qtyToAdd;
      itemObj.subtotal = Math.round(itemObj.price * qtyToAdd * 100) / 100;
      this.data.items.push(itemObj);
    }

    // Save and update UI
    this.saveCart();

    // Trigger visual animations
    if (sourceBtn) {
      this.animateFlyToCart(sourceBtn);
    }

    // Show success notification as specified
    showToast('Added to cart successfully!', 'success');

    // Optionally sync with backend if authenticated student session exists
    if (typeof API !== 'undefined' && typeof Auth !== 'undefined' && Auth.currentUser && itemObj.product_id) {
      API.post('/api/cart/add', {
        product_id: itemObj.product_id,
        quantity: qtyToAdd
      }).catch(() => {
        // Silent catch for cross-canteen or session mismatches during showcase browsing
      });
    }

    return this.data;
  },

  // Alias for backward compatibility
  async addToCart(productOrId, quantity = 1, sourceBtn = null) {
    return this.addItem(productOrId, quantity, sourceBtn);
  },

  async updateQuantity(cartItemId, newQuantity) {
    const id = parseInt(cartItemId);
    const item = this.data.items.find(i => i.id === id || i.product_id === id);
    if (!item) return;

    const qty = parseInt(newQuantity);

    if (qty <= 0) {
      return this.removeItem(id);
    }

    if (item.stock_quantity && qty > item.stock_quantity) {
      showToast(`Cannot exceed available stock (${item.stock_quantity} units).`, 'warning');
      return;
    }

    item.quantity = qty;
    item.subtotal = Math.round(item.quantity * item.price * 100) / 100;
    this.saveCart();

    return this.data;
  },

  async removeItem(cartItemId) {
    const id = parseInt(cartItemId);
    const beforeCount = this.data.items.length;
    this.data.items = this.data.items.filter(i => i.id !== id && i.product_id !== id);

    if (this.data.items.length < beforeCount) {
      this.saveCart();
      showToast('Item removed from cart.', 'info');
    }

    return this.data;
  },

  async clear() {
    this.data.items = [];
    this.saveCart();
    showToast('Cart cleared.', 'info');

    return this.data;
  },

  animateFlyToCart(sourceElement) {
    const targetCart = document.getElementById('nav-cart-btn') || document.querySelector('.cart-btn');
    if (!targetCart || !sourceElement) return;

    const sourceRect = sourceElement.getBoundingClientRect();
    const targetRect = targetCart.getBoundingClientRect();

    const clone = document.createElement('div');
    clone.className = 'flying-cart-clone';
    
    // Look for image inside or nearby source
    const imgEl = sourceElement.closest('.product-card, .showcase-stage-card')?.querySelector('img');
    if (imgEl) {
      clone.innerHTML = `<img src="${imgEl.src}" style="width:100%;height:100%;border-radius:50%;object-fit:cover;" />`;
    } else {
      clone.innerHTML = `<div style="width:100%;height:100%;background:#F5C451;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:1.5rem;">🍽️</div>`;
    }

    clone.style.left = `${sourceRect.left + sourceRect.width / 2 - 30}px`;
    clone.style.top = `${sourceRect.top + sourceRect.height / 2 - 30}px`;

    document.body.appendChild(clone);

    requestAnimationFrame(() => {
      clone.style.transform = `scale(0.3)`;
      clone.style.left = `${targetRect.left + targetRect.width / 2 - 15}px`;
      clone.style.top = `${targetRect.top + targetRect.height / 2 - 15}px`;
      clone.style.opacity = '0.5';
    });

    setTimeout(() => {
      clone.remove();
      this.updateBadge();
    }, 750);
  },

  openDrawer() {
    let backdrop = document.getElementById('cart-drawer-backdrop');
    let drawer = document.getElementById('cart-drawer');
    
    // If not found, dynamically inject cart drawer
    if (!backdrop || !drawer) {
      this.injectDrawerElements();
      backdrop = document.getElementById('cart-drawer-backdrop');
      drawer = document.getElementById('cart-drawer');
    }

    if (backdrop && drawer) {
      backdrop.classList.add('active');
      drawer.classList.add('active');
      this.renderDrawer();
    } else {
      window.location.href = '/cart';
    }
  },

  closeDrawer() {
    const backdrop = document.getElementById('cart-drawer-backdrop');
    const drawer = document.getElementById('cart-drawer');
    if (backdrop && drawer) {
      backdrop.classList.remove('active');
      drawer.classList.remove('active');
    }
  },

  injectDrawerElements() {
    if (document.getElementById('cart-drawer')) return;

    const backdrop = document.createElement('div');
    backdrop.id = 'cart-drawer-backdrop';
    backdrop.className = 'cart-drawer-backdrop';
    backdrop.onclick = () => Cart.closeDrawer();
    document.body.appendChild(backdrop);

    const drawer = document.createElement('aside');
    drawer.id = 'cart-drawer';
    drawer.className = 'cart-drawer';
    drawer.setAttribute('aria-label', 'Shopping Cart');
    drawer.innerHTML = `
      <div class="cart-drawer-header">
        <h3 class="cart-drawer-title"><span>🛒</span> Your Cart</h3>
        <button type="button" onclick="Cart.closeDrawer()" class="modal-close" aria-label="Close cart">&times;</button>
      </div>
      <div style="background:var(--rec-primary-soft, #EDE9FE); padding:10px 24px; font-size:0.85rem; font-weight:700; color:var(--rec-primary, #6D28D9);" id="cart-drawer-canteen-name">
        Presentation Cart
      </div>
      <div id="cart-drawer-items-list" class="cart-drawer-items"></div>
      <div class="cart-drawer-footer">
        <div class="cart-summary-line" style="display:flex; justify-content:space-between; margin-bottom:6px; font-size:0.9rem; color:var(--rec-text-secondary);">
          <span>Total Items</span>
          <span id="cart-drawer-total-items" style="font-weight:700;">0 items</span>
        </div>
        <div class="cart-summary-line" style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:0.95rem; color:var(--rec-text-secondary);">
          <span>Subtotal</span>
          <span id="cart-drawer-subtotal" style="font-weight:700;">₹0.00</span>
        </div>
        <div class="cart-summary-total" style="display:flex; justify-content:space-between; margin-bottom:14px; font-size:1.15rem; font-weight:900; color:var(--rec-primary, #6D28D9); border-top:1px dashed var(--rec-border, #E2E8F0); padding-top:10px;">
          <span>Grand Total</span>
          <span id="cart-drawer-total">₹0.00</span>
        </div>
        <a href="/checkout" id="cart-drawer-checkout-btn" class="btn btn-primary btn-lg" style="width:100%; text-align:center; display:block;">
          Proceed to Checkout &rarr;
        </a>
      </div>
    `;
    document.body.appendChild(drawer);
  },

  renderDrawer() {
    const itemsContainer = document.getElementById('cart-drawer-items-list');
    const canteenBanner = document.getElementById('cart-drawer-canteen-name');
    const subtotalEl = document.getElementById('cart-drawer-subtotal');
    const totalEl = document.getElementById('cart-drawer-total');
    const totalItemsEl = document.getElementById('cart-drawer-total-items');
    const checkoutBtn = document.getElementById('cart-drawer-checkout-btn');

    const totalItems = this.data.total_items || 0;
    const subtotal = this.data.subtotal || 0;

    if (totalItemsEl) {
      totalItemsEl.textContent = `${totalItems} ${totalItems === 1 ? 'item' : 'items'}`;
    }

    if (canteenBanner) {
      canteenBanner.textContent = this.data.canteen_name 
        ? `From: ${this.data.canteen_name}` 
        : (totalItems > 0 ? 'Live Presentation Cart' : 'Cart is empty');
    }

    const formattedSubtotal = typeof formatINR === 'function' ? formatINR(subtotal) : `₹${subtotal.toFixed(2)}`;
    if (subtotalEl) subtotalEl.textContent = formattedSubtotal;
    if (totalEl) totalEl.textContent = formattedSubtotal;

    if (checkoutBtn) {
      checkoutBtn.style.pointerEvents = totalItems === 0 ? 'none' : 'auto';
      checkoutBtn.style.opacity = totalItems === 0 ? '0.5' : '1';
    }

    if (!itemsContainer) return;

    if (!this.data.items || this.data.items.length === 0) {
      itemsContainer.innerHTML = `
        <div style="text-align:center; padding: 48px 16px; color:var(--rec-text-muted);">
          <div style="font-size: 3.5rem; margin-bottom: 14px; filter: drop-shadow(0 4px 10px rgba(0,0,0,0.1));">🛒</div>
          <p style="font-weight: 800; font-size:1.1rem; color:var(--rec-text-secondary); margin-bottom: 6px;">Your cart is empty</p>
          <p style="font-size: 0.88rem; line-height: 1.4; color:var(--rec-text-muted); max-width: 260px; margin: 0 auto 18px;">
            Browse campus signature dishes and add your favorites to pre-order with zero queue!
          </p>
          <a href="/canteens" class="btn btn-primary btn-sm" onclick="Cart.closeDrawer()">Explore Canteens &rarr;</a>
        </div>
      `;
      return;
    }

    itemsContainer.innerHTML = this.data.items.map(item => {
      const itemSubtotal = typeof formatINR === 'function' ? formatINR(item.subtotal) : `₹${item.subtotal.toFixed(2)}`;
      const itemPrice = typeof formatINR === 'function' ? formatINR(item.price) : `₹${item.price.toFixed(2)}`;
      const itemId = item.id || item.product_id;

      const itemImgUrl = this.resolveImageUrl(item);

      return `
        <div class="cart-item-row" style="display:flex; align-items:center; gap:12px; padding:14px 0; border-bottom:1px solid var(--rec-border, #E2E8F0);">
          <img src="${itemImgUrl}" alt="${item.name}" class="cart-item-thumb" style="width:58px; height:58px; border-radius:10px; object-fit:cover; border:1px solid var(--rec-border, #E2E8F0);" onerror="this.onerror=null; this.src='/images/food/default.jpg';" />
          
          <div class="cart-item-info" style="flex:1; min-width:0;">
            <div class="cart-item-name" style="font-weight:700; color:var(--rec-text-primary); font-size:0.95rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;" title="${item.name}">${item.name}</div>
            ${item.canteen_name ? `
              <div style="font-size:0.75rem; color:var(--rec-primary, #6D28D9); font-weight:700; margin-top:2px;">
                🏫 ${item.canteen_name}
              </div>
            ` : ''}
            <div class="cart-item-price" style="font-size:0.85rem; color:var(--rec-text-muted); margin-top:2px;">
              ${itemPrice} each
            </div>
          </div>

          <div class="qty-stepper" style="display:flex; align-items:center; gap:4px; background:var(--rec-bg-secondary, #F1F5F9); border:1px solid var(--rec-border, #CBD5E1); border-radius:8px; padding:2px 4px;">
            <button type="button" onclick="Cart.updateQuantity(${itemId}, ${item.quantity - 1})" title="Decrease quantity" style="background:none; border:none; cursor:pointer; font-weight:800; font-size:1.1rem; padding:2px 8px; color:var(--rec-primary, #6D28D9);">-</button>
            <span style="font-weight:800; min-width:20px; text-align:center; font-size:0.9rem;">${item.quantity}</span>
            <button type="button" onclick="Cart.updateQuantity(${itemId}, ${item.quantity + 1})" title="Increase quantity" style="background:none; border:none; cursor:pointer; font-weight:800; font-size:1.1rem; padding:2px 8px; color:var(--rec-primary, #6D28D9);">+</button>
          </div>

          <div style="text-align:right; min-width:70px;">
            <div style="font-weight:800; color:var(--rec-primary, #6D28D9); font-size:0.95rem;">${itemSubtotal}</div>
            <button type="button" onclick="Cart.removeItem(${itemId})" style="background:none; border:none; color:#EF4444; font-size:0.75rem; cursor:pointer; margin-top:4px; font-weight:700;" title="Remove this item">Remove</button>
          </div>
        </div>
      `;
    }).join('');
  }
};

// Initialize Cart on DOMContentLoaded
document.addEventListener('DOMContentLoaded', () => {
  Cart.loadCart();
});
