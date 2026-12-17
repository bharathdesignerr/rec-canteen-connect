/**
 * REC Canteen Connect - Student Portal Controller
 */

const StudentApp = {
  activeCanteenId: null,
  allProducts: [],
  selectedCategory: 'all',

  categoriesLoaded: false,

  // 1. HOME LANDING PAGE INIT
  async initHomePage() {
    this.initCategoryNav();
    this.loadCanteens('home-canteens-grid');
    this.loadFeaturedProducts('home-featured-grid');
    this.initSearchFilter();
  },

  async initCategoryNav() {
    const container = document.getElementById('categories-drawer-grid');
    if (!container || this.categoriesLoaded) return;
    try {
      const res = await API.get('/api/categories');
      if (res.success && res.categories) {
        container.innerHTML = res.categories.map(c => `
          <a href="/canteens?category=${c.id}" class="category-card-item" onclick="StudentApp.closeCategoryDrawer()">
            <span class="category-card-icon">${c.icon || '🍽️'}</span>
            <div style="flex:1;">
              <div style="font-weight:700; color:var(--rec-text-primary); font-size:0.95rem;">${c.name}</div>
              <div style="font-size:0.75rem; color:var(--rec-text-muted);">View Campus Counters &rarr;</div>
            </div>
          </a>
        `).join('');
        this.categoriesLoaded = true;
      }
    } catch (err) {
      console.error('Error loading navigation categories:', err);
    }
  },

  toggleCategoryDrawer() {
    const drawer = document.getElementById('categories-mega-drawer');
    const backdrop = document.getElementById('categories-drawer-backdrop');
    const toggleBtn = document.getElementById('categories-nav-btn');
    if (!drawer) return;

    const isOpen = drawer.classList.contains('open');
    if (isOpen) {
      this.closeCategoryDrawer();
    } else {
      drawer.classList.add('open');
      if (backdrop) backdrop.classList.add('open');
      if (toggleBtn) {
        toggleBtn.setAttribute('aria-expanded', 'true');
        toggleBtn.classList.add('active');
      }
      this.initCategoryNav();
      document.body.style.overflow = 'hidden';
    }
  },

  closeCategoryDrawer() {
    const drawer = document.getElementById('categories-mega-drawer');
    const backdrop = document.getElementById('categories-drawer-backdrop');
    const toggleBtn = document.getElementById('categories-nav-btn');
    if (drawer) drawer.classList.remove('open');
    if (backdrop) backdrop.classList.remove('open');
    if (toggleBtn) {
      toggleBtn.setAttribute('aria-expanded', 'false');
      toggleBtn.classList.remove('active');
    }
    document.body.style.overflow = '';
  },

  allCanteens: [],
  activeCanteen: null,

  // 2. CANTEENS DIRECTORY INIT
  async initCanteensPage() {
    await this.loadCanteens('all-canteens-grid');
    
    // Bind search input & URL params
    const searchInput = document.getElementById('canteen-search-input');
    if (searchInput) {
      const urlParams = new URLSearchParams(window.location.search);
      const queryParam = urlParams.get('q') || urlParams.get('search');
      if (queryParam) {
        searchInput.value = queryParam;
        this.filterCanteensInput();
      }
      searchInput.addEventListener('input', () => this.filterCanteensInput());
      searchInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          this.filterCanteensInput();
        }
      });
    }
  },

  clearCanteenSearch() {
    const searchInput = document.getElementById('canteen-search-input');
    if (searchInput) {
      searchInput.value = '';
    }
    const clearBtn = document.getElementById('canteen-search-clear-btn');
    if (clearBtn) clearBtn.style.display = 'none';
    this.filterCanteensInput();
  },

  filterCanteensInput() {
    const searchInput = document.getElementById('canteen-search-input');
    if (!searchInput || !this.allCanteens) return;
    const q = searchInput.value.toLowerCase().trim();
    const clearBtn = document.getElementById('canteen-search-clear-btn');
    if (clearBtn) {
      clearBtn.style.display = q ? 'inline-block' : 'none';
    }

    const container = document.getElementById('all-canteens-grid');
    if (!container) return;

    if (!q) {
      this.renderCanteenCards(this.allCanteens, 'all-canteens-grid');
      return;
    }

    const filtered = this.allCanteens.filter(c => {
      const name = (c.name || '').toLowerCase();
      const tagline = (c.tagline || '').toLowerCase();
      const desc = (c.description || '').toLowerCase();
      const loc = (c.location || '').toLowerCase();
      const code = (c.code || '').toLowerCase();
      const menuItems = (c.menu_items || []).join(' ').toLowerCase();
      const categories = (c.categories || []).join(' ').toLowerCase();

      return name.includes(q) ||
             tagline.includes(q) ||
             desc.includes(q) ||
             loc.includes(q) ||
             code.includes(q) ||
             menuItems.includes(q) ||
             categories.includes(q);
    });

    if (filtered.length === 0) {
      container.innerHTML = `
        <div style="grid-column: 1 / -1; text-align:center; padding: 60px 20px; color:var(--rec-text-muted);">
          <div style="font-size: 3rem; margin-bottom: 12px;">🔍</div>
          <h3 style="font-size: 1.25rem; font-weight: 800; color:var(--rec-text-primary); margin-bottom: 6px;">No campus canteens found</h3>
          <p>No dining outlets matched "${q}". Try another keyword or reset the filter.</p>
          <button class="btn btn-outline btn-sm" onclick="StudentApp.clearCanteenSearch()" style="margin-top:16px;">
            Reset Search
          </button>
        </div>
      `;
    } else {
      this.renderCanteenCards(filtered, 'all-canteens-grid');
    }
  },

  renderCanteenCards(canteens, containerId) {
    const el = document.getElementById(containerId);
    if (!el) return;
    el.innerHTML = canteens.map(c => {
      const isOpen = (c.is_open !== undefined) ? c.is_open : true;
      const statusBadge = isOpen
        ? `<span class="badge badge-success canteen-status-badge">● Open Now</span>`
        : `<span class="badge badge-danger canteen-status-badge" style="background:#DC2626; color:#ffffff; font-weight:800;">● CLOSED</span>`;

      const timingText = isOpen
        ? `<span class="canteen-meta-item">🕒 ${c.opening_time} - ${c.closing_time}</span>`
        : `<span class="canteen-meta-item" style="color:#DC2626; font-weight:700;">🕒 Currently Closed — Opens at ${c.opening_time}</span>`;

      const actionBtn = isOpen
        ? `<a href="/canteens/${c.id}" class="btn btn-primary" style="width: 100%; box-shadow:var(--rec-glow-primary);">
             View Menu & Order &rarr;
           </a>`
        : `<a href="/canteens/${c.id}" class="btn btn-outline" style="width: 100%; border-color:#DC2626; color:#DC2626; font-weight:700;">
             View Menu & Prices &rarr;
           </a>`;

      return `
      <div class="canteen-card ${isOpen ? '' : 'canteen-closed'}" style="${isOpen ? '' : 'border: 1.5px solid #FCA5A5;'}">
        <div class="canteen-image-wrap">
          <img src="${c.image_url || '/images/canteens/default.jpg'}" alt="${c.name}" loading="lazy" />
          <span class="canteen-code-badge">REC-${c.code}</span>
          ${statusBadge}
        </div>
        <div class="canteen-info">
          <div style="display:flex; justify-content:space-between; align-items:flex-start;">
            <h3 class="canteen-name">${c.name}</h3>
            ${!isOpen ? `<span class="badge badge-danger" style="font-size:0.75rem; background:#FEE2E2; color:#B91C1C; border:1px solid #FCA5A5; padding:2px 8px; font-weight:800;">CLOSED</span>` : ''}
          </div>
          <div class="canteen-tagline">${c.tagline || 'Campus Dining'}</div>
          <p class="canteen-desc">${c.description || ''}</p>
          <div class="canteen-meta">
            <span class="canteen-meta-item">📍 ${c.location}</span>
            ${timingText}
          </div>
          <div style="margin-top: 18px;">
            ${actionBtn}
          </div>
        </div>
      </div>
      `;
    }).join('');
  },

  async loadCanteens(containerId) {
    const el = document.getElementById(containerId);
    if (!el) return;
    try {
      const res = await API.get('/api/canteens');
      if (res.success && res.canteens) {
        this.allCanteens = res.canteens;
        this.renderCanteenCards(this.allCanteens, containerId);
      }
    } catch (e) {
      el.innerHTML = `<div class="card text-center text-muted">Failed to load campus canteens.</div>`;
    }
  },
  async initMenuPage(canteenId) {
    this.activeCanteenId = canteenId;
    try {
      const res = await API.get(`/api/canteens/${canteenId}`);
      if (!res.success) {
        showToast('Canteen details could not be loaded.', 'error');
        return;
      }

      const canteen = res.canteen;
      this.activeCanteen = canteen;

      // Closed canteen warning notice banner
      if (!canteen.is_open) {
        const existingAlert = document.getElementById('canteen-closed-notice');
        if (!existingAlert) {
          const banner = document.createElement('div');
          banner.id = 'canteen-closed-notice';
          banner.style.cssText = 'background:#FEF2F2; border:1.5px solid #F87171; color:#991B1B; padding:16px 20px; border-radius:12px; margin-bottom:24px; font-weight:700; display:flex; align-items:center; gap:12px; font-size:1rem; box-shadow:0 2px 8px rgba(220,38,38,0.08);';
          banner.innerHTML = `
            <span style="font-size:1.6rem;">⚠️</span>
            <div>
              <div style="font-size:1.05rem;"><strong>${canteen.name} is currently closed.</strong></div>
              <div style="font-size:0.9rem; font-weight:500; margin-top:2px;">
                This canteen is currently closed. Ordering will be available when it opens at <strong>${canteen.opening_time}</strong>. You may browse the menu and item prices below.
              </div>
            </div>
          `;
          const mainEl = document.querySelector('main.container');
          if (mainEl) mainEl.insertBefore(banner, mainEl.firstChild);
        }
      }

      // Populate Canteen Header
      const nameEl = document.getElementById('menu-canteen-name');
      const tagEl = document.getElementById('menu-canteen-tagline');
      const locEl = document.getElementById('menu-canteen-location');
      const timeEl = document.getElementById('menu-canteen-time');
      const codeEl = document.getElementById('menu-canteen-code');
      const bannerEl = document.getElementById('menu-canteen-banner');

      if (nameEl) nameEl.textContent = canteen.name;
      if (tagEl) tagEl.textContent = canteen.tagline || 'REC Campus Dining';
      if (locEl) locEl.innerHTML = `📍 ${canteen.location}`;
      if (timeEl) timeEl.innerHTML = `⏰ ${canteen.opening_time} - ${canteen.closing_time}`;
      if (codeEl) codeEl.textContent = `TOKEN PREFIX: REC-${canteen.code}`;
      if (bannerEl && canteen.image_url) bannerEl.src = canteen.image_url;
      const statusBadgeEl = document.getElementById('menu-canteen-status-badge');
      if (statusBadgeEl) {
        if (canteen.is_open) {
          statusBadgeEl.className = 'badge badge-success';
          statusBadgeEl.textContent = '● Open Now';
          statusBadgeEl.style.cssText = 'background:#10B981; color:#ffffff; font-weight:800;';
        } else {
          statusBadgeEl.className = 'badge badge-danger';
          statusBadgeEl.textContent = '● CLOSED';
          statusBadgeEl.style.cssText = 'background:#DC2626; color:#ffffff; font-weight:800;';
        }
      }

      // Flatten products
      this.allProducts = [];
      res.menu.forEach(cat => {
        cat.products.forEach(p => {
          this.allProducts.push(p);
        });
      });

      // Render Categories Pills
      this.renderMenuCategories(res.menu);
      this.renderProductCards(this.allProducts);
      this.initSearchFilter();

    } catch (e) {
      console.error(e);
      showToast('Error loading canteen menu.', 'error');
    }
  },

  async loadCategories(containerId) {
    const el = document.getElementById(containerId);
    if (!el) return;
    try {
      const res = await API.get('/api/categories');
      if (res.success && res.categories) {
        el.innerHTML = `
          <button class="category-pill active" onclick="StudentApp.filterCategory('all', this)">
            <span class="pill-icon">✨</span> All Categories
          </button>
          ${res.categories.map(c => `
            <button class="category-pill" onclick="StudentApp.filterCategory(${c.id}, this)">
              <span class="pill-icon">${c.icon || '🍽️'}</span> ${c.name}
            </button>
          `).join('')}
        `;
      }
    } catch (e) {
      console.error(e);
    }
  },

  async loadCanteens(containerId) {
    const el = document.getElementById(containerId);
    if (!el) return;
    try {
      const res = await API.get('/api/canteens');
      if (res.success && res.canteens) {
        el.innerHTML = res.canteens.map(c => `
          <div class="canteen-card">
            <div class="canteen-image-wrap">
              <img src="${c.image_url || '/images/canteens/default.jpg'}" alt="${c.name}" loading="lazy" />
              <span class="canteen-code-badge">REC-${c.code}</span>
              <span class="badge badge-success canteen-status-badge">● Open Now</span>
            </div>
            <div class="canteen-info">
              <h3 class="canteen-name">${c.name}</h3>
              <div class="canteen-tagline">${c.tagline || 'Campus Dining'}</div>
              <p class="canteen-desc">${c.description || ''}</p>
              <div class="canteen-meta">
                <span class="canteen-meta-item">📍 ${c.location}</span>
                <span class="canteen-meta-item">🕒 ${c.opening_time}</span>
              </div>
              <div style="margin-top: 16px;">
                <a href="/canteens/${c.id}" class="btn btn-primary" style="width: 100%;">
                  View Full Menu & Order
                </a>
              </div>
            </div>
          </div>
        `).join('');
      }
    } catch (e) {
      el.innerHTML = `<div class="card text-center text-muted">Failed to load campus canteens.</div>`;
    }
  },

  async loadFeaturedProducts(containerId) {
    const el = document.getElementById(containerId);
    if (!el) return;
    try {
      const res = await API.get('/api/products/featured');
      if (res.success && res.products) {
        // Store featured products in memory cache so Add to Cart always has full details & image_url
        const existingIds = new Set((this.allProducts || []).map(p => p.id));
        if (!Array.isArray(this.allProducts)) this.allProducts = [];
        res.products.forEach(p => {
          if (!existingIds.has(p.id)) {
            this.allProducts.push(p);
          }
        });
        el.innerHTML = res.products.map(p => this.renderProductCardHtml(p)).join('');
      }
    } catch (e) {
      console.error(e);
    }
  },

  renderMenuCategories(menuGroups) {
    const scroller = document.getElementById('menu-category-scroller');
    if (!scroller) return;

    scroller.innerHTML = `
      <button class="category-pill active" onclick="StudentApp.filterMenuCategory('all', this)">
        <span class="pill-icon">✨</span> All Items (${this.allProducts.length})
      </button>
      ${menuGroups.map(mg => `
        <button class="category-pill" onclick="StudentApp.filterMenuCategory(${mg.category_id}, this)">
          <span class="pill-icon">${mg.icon}</span> ${mg.category_name} (${mg.products.length})
        </button>
      `).join('')}
    `;
  },

  filterMenuCategory(categoryId, btnElement) {
    document.querySelectorAll('#menu-category-scroller .category-pill').forEach(b => b.classList.remove('active'));
    if (btnElement) btnElement.classList.add('active');

    if (categoryId === 'all') {
      this.renderProductCards(this.allProducts);
    } else {
      const filtered = this.allProducts.filter(p => p.category_id === categoryId);
      this.renderProductCards(filtered);
    }
  },

  renderProductCards(products) {
    const el = document.getElementById('menu-products-grid');
    if (!el) return;

    if (products.length === 0) {
      el.innerHTML = `
        <div style="grid-column: 1 / -1; text-align:center; padding: 50px 20px; color:var(--rec-text-muted);">
          <div style="font-size: 2.5rem; margin-bottom: 12px;">🔍</div>
          <p style="font-weight: 700; color:var(--rec-text-secondary);">No food items found matching your criteria</p>
        </div>
      `;
      return;
    }

    el.innerHTML = products.map(p => this.renderProductCardHtml(p)).join('');
  },

  renderProductCardHtml(p) {
    const isSoldOut = p.is_sold_out || p.stock <= 0;
    const isLowStock = !isSoldOut && p.is_low_stock;

    let stockBadge = `<span class="badge badge-success">● In Stock</span>`;
    if (isSoldOut) {
      stockBadge = `<span class="badge badge-danger">Sold Out</span>`;
    } else if (isLowStock) {
      stockBadge = `<span class="badge badge-warning">⚡ Only ${p.stock} left</span>`;
    }

    const priceHtml = p.discount_price ? `
      <span class="price-current">${formatINR(p.discount_price)}</span>
      <span class="price-original">${formatINR(p.price)}</span>
    ` : `
      <span class="price-current">${formatINR(p.price)}</span>
    `;

    const isCanteenClosed = this.activeCanteen && this.activeCanteen.is_open === false;
    let addBtnHtml = '';
    if (isCanteenClosed) {
      addBtnHtml = `
        <button 
          class="add-btn" 
          disabled 
          title="This canteen is currently closed. Ordering will be available when it opens." 
          style="background:#E2E8F0; color:#64748B; cursor:not-allowed; border:none; font-weight:700;">
          Closed
        </button>
      `;
    } else {
      addBtnHtml = `
        <button 
          class="add-btn" 
          onclick="StudentApp.addToCart(${p.id}, this)"
          ${isSoldOut ? 'disabled' : ''}>
          ${isSoldOut ? 'Sold Out' : '+ Add'}
        </button>
      `;
    }

    const productImage = (typeof Cart !== 'undefined' && typeof Cart.resolveImageUrl === 'function')
      ? Cart.resolveImageUrl(p)
      : (p.image_url || p.image_path || p.image || '/images/food/default.jpg');

    return `
      <div class="product-card" id="product-card-${p.id}">
        <div class="product-thumb-wrap">
          <img src="${productImage}" alt="${p.name}" loading="lazy" onerror="this.onerror=null; this.src='/images/food/default.jpg';" />
          <div class="diet-tag-floating">
            <span class="diet-indicator ${p.is_veg ? 'veg' : 'non-veg'}"></span>
          </div>
          <div class="product-stock-tag">${stockBadge}</div>
        </div>
        <div class="product-body">
          <div class="product-category-sub">${p.canteen_name || p.category_name}</div>
          <h4 class="product-title">${p.name}</h4>
          <p class="product-desc">${p.description || ''}</p>
          <div class="product-footer">
            <div class="price-box">
              ${priceHtml}
              <span style="font-size:0.75rem; color:var(--rec-text-muted);">⏱️ ~${p.prep_time_minutes || 10}m</span>
            </div>
            ${addBtnHtml}
          </div>
        </div>
      </div>
    `;
  },

  async addToCart(productId, btn) {
    if (this.activeCanteen && this.activeCanteen.is_open === false) {
      showToast("This canteen is currently closed. Ordering will be available when it opens.", "error");
      return;
    }
    const p = (this.allProducts || []).find(x => x.id === productId);
    if (p) {
      const resolvedImg = (typeof Cart !== 'undefined' && typeof Cart.resolveImageUrl === 'function')
        ? Cart.resolveImageUrl(p)
        : (p.image_url || p.image_path || p.image || '/images/food/default.jpg');
      await Cart.addItem({
        id: p.id,
        product_id: p.id,
        name: p.name,
        price: parseFloat(p.discount_price || p.price) || 0,
        image_url: resolvedImg,
        canteen_id: p.canteen_id || this.activeCanteenId,
        canteen_name: p.canteen_name || (document.getElementById('menu-canteen-name')?.textContent || document.getElementById('canteen-name')?.textContent || 'Campus Outlet'),
        stock_quantity: p.stock ?? 50
      }, 1, btn);
    } else {
      await Cart.addItem(productId, 1, btn);
    }
  },

  initSearchFilter() {
    const globalSearch = document.getElementById('global-food-search');
    if (globalSearch) {
      globalSearch.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          const q = globalSearch.value.trim();
          window.location.href = `/canteens${q ? '?q=' + encodeURIComponent(q) : ''}`;
        }
      });
    }

    const menuSearch = document.getElementById('menu-search-input');
    if (menuSearch) {
      menuSearch.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase().trim();
        if (!this.allProducts || this.allProducts.length === 0) return;

        const filtered = this.allProducts.filter(p => 
          p.name.toLowerCase().includes(query) ||
          (p.description && p.description.toLowerCase().includes(query)) ||
          (p.category_name && p.category_name.toLowerCase().includes(query))
        );
        this.renderProductCards(filtered);
      });
    }
  },

  // 4. CHECKOUT PAGE
  async initCheckoutPage() {
    await Cart.loadCart();
    const cart = Cart.data;

    if (!cart.items || cart.items.length === 0) {
      window.location.href = '/cart';
      return;
    }

    const canteenHeader = document.getElementById('checkout-canteen-title');
    const itemsContainer = document.getElementById('checkout-items-list');
    const subtotalEl = document.getElementById('checkout-subtotal');
    const totalEl = document.getElementById('checkout-total');

    if (canteenHeader) canteenHeader.textContent = cart.canteen_name || 'Selected Canteen';
    if (subtotalEl) subtotalEl.textContent = formatINR(cart.subtotal);
    if (totalEl) totalEl.textContent = formatINR(cart.subtotal);

    if (itemsContainer) {
      itemsContainer.innerHTML = cart.items.map(i => `
        <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 0; border-bottom:1px solid var(--rec-border);">
          <div style="display:flex; align-items:center; gap:10px;">
            <img src="${i.image_url || '/images/food/default.jpg'}" style="width:40px;height:40px;border-radius:6px;object-fit:cover;" />
            <div>
              <div style="font-weight:700; font-size:0.95rem;">${i.name}</div>
              <div style="font-size:0.8rem; color:var(--rec-text-muted);">${formatINR(i.price)} × ${i.quantity}</div>
            </div>
          </div>
          <div style="font-weight:700; color:var(--rec-primary);">${formatINR(i.subtotal)}</div>
        </div>
      `).join('');
    }
  },

  async submitOrder(paymentMethod = 'PAY_AT_PICKUP') {
    const submitBtn = document.getElementById('place-order-btn');
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = 'Processing Order...';
    }

    const notesInput = document.getElementById('pickup-notes-input');
    const pickupNotes = notesInput ? notesInput.value : '';

    try {
      let endpoint = '/api/orders/checkout';
      if (paymentMethod === 'FACULTY_DEMO') {
        endpoint = '/api/demo/checkout';
      }

      const res = await API.post(endpoint, {
        payment_method: paymentMethod,
        pickup_notes: pickupNotes
      });

      if (res.success && res.order) {
        showToast('🎉 Order placed successfully! Queue token generated.', 'success');
        setTimeout(() => {
          window.location.href = `/receipt/${res.order.id}`;
        }, 1000);
      }
    } catch (err) {
      showToast(err.message || 'Checkout failed. Please try again.', 'error');
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Confirm & Place Pre-Order';
      }
    }
  },

  // 5. ORDER DETAILS & LIVE 3-STAGE CANTEEN TRACKING
  async initOrderTracking(orderId) {
    this.pollOrderDetails(orderId);
    // Recurring poll every 3.5 seconds for instant real-time counter updates
    setInterval(() => this.pollOrderDetails(orderId), 3500);
  },

  async pollOrderDetails(orderId) {
    try {
      const res = await API.get(`/api/orders/${orderId}`);
      if (!res.success || !res.order) return;

      const order = res.order;
      this.updateOrderUI(order);
    } catch (e) {
      console.warn('Polling error:', e);
    }
  },

  updateOrderUI(order) {
    const tokenDisplay = order.token || order.order_number || 'REC-TOKEN';
    const tokenEl = document.getElementById('order-token-display');
    const tokenPill = document.getElementById('queue-token-pill');
    const qrImg = document.getElementById('order-qr-image');
    const statusPill = document.getElementById('order-status-pill');
    const paymentPill = document.getElementById('order-payment-pill');

    if (tokenEl) tokenEl.textContent = tokenDisplay;
    if (tokenPill) tokenPill.textContent = tokenDisplay;
    if (qrImg && order.qr_image_url) qrImg.src = order.qr_image_url;

    // 1. Live Queue Position Box
    const queuePosEl = document.getElementById('queue-position-num');
    const queueSpotSub = document.getElementById('queue-spot-sub');
    const queueAheadEl = document.getElementById('queue-ahead-count');
    const queueEstEl = document.getElementById('queue-est-time');
    const queueMsgEl = document.getElementById('queue-dynamic-message');
    const queueSyncEl = document.getElementById('queue-last-sync');

    if (queuePosEl) {
      if (order.order_status === 'Collected' || order.order_status === 'Completed') {
        queuePosEl.textContent = '✓';
        if (queueSpotSub) queueSpotSub.textContent = 'Handed Over';
      } else if (order.order_status === 'Verified') {
        queuePosEl.textContent = 'READY';
        if (queueSpotSub) queueSpotSub.textContent = 'At Counter';
      } else if (order.queue_position) {
        queuePosEl.textContent = `#${order.queue_position}`;
        if (queueSpotSub) queueSpotSub.textContent = order.queue_position === 1 ? 'Next In Line' : 'In Queue';
      } else {
        queuePosEl.textContent = '#1';
        if (queueSpotSub) queueSpotSub.textContent = 'Queue Active';
      }
    }

    if (queueAheadEl) {
      queueAheadEl.textContent = (order.orders_ahead !== undefined && order.orders_ahead !== null) ? order.orders_ahead : '0';
    }

    if (queueEstEl) {
      queueEstEl.textContent = order.estimated_wait_time || '~1-2 mins';
    }

    if (queueMsgEl && order.queue_message) {
      queueMsgEl.textContent = order.queue_message;
    }

    if (queueSyncEl && order.queue_updated_at) {
      queueSyncEl.textContent = `Counter Synced • ${order.queue_updated_at}`;
    }

    // 2. Status Pill Display
    if (statusPill) {
      statusPill.className = 'badge';
      if (order.order_status === 'Placed' || order.order_status === 'Confirmed') {
        statusPill.textContent = 'Order Confirmed';
        statusPill.classList.add('badge-purple');
      } else if (order.order_status === 'Verified') {
        statusPill.textContent = 'Verified at Counter';
        statusPill.classList.add('badge-gold');
      } else if (order.order_status === 'Collected' || order.order_status === 'Completed') {
        statusPill.textContent = 'Order Collected ✓';
        statusPill.classList.add('badge-success');
      } else if (order.order_status === 'Cancelled') {
        statusPill.textContent = 'Cancelled';
        statusPill.classList.add('badge-danger');
      } else {
        statusPill.textContent = order.order_status;
        statusPill.classList.add('badge-purple');
      }
    }

    if (paymentPill) {
      paymentPill.textContent = order.payment_status;
      paymentPill.className = `badge ${order.payment_status === 'Paid' ? 'badge-success' : 'badge-gold'}`;
    }

    // 3. Modern 3-Stage Connected Progress Line
    const node1 = document.getElementById('tracker-node-1');
    const conn12 = document.getElementById('connector-1-2');
    const node2 = document.getElementById('tracker-node-2');
    const conn23 = document.getElementById('connector-2-3');
    const node3 = document.getElementById('tracker-node-3');

    const callout = document.getElementById('tracker-stage-callout');
    const calloutIcon = document.getElementById('tracker-callout-icon');
    const calloutTitle = document.getElementById('tracker-callout-title');
    const calloutDesc = document.getElementById('tracker-callout-desc');

    if (node1 && node2 && node3) {
      node1.className = 'tracker-node';
      node2.className = 'tracker-node';
      node3.className = 'tracker-node';
      if (conn12) conn12.className = 'tracker-connector';
      if (conn23) conn23.className = 'tracker-connector';

      const isCollected = order.order_status === 'Collected' || order.order_status === 'Completed';
      const isVerified = order.order_status === 'Verified' || ['Accepted', 'Preparing', 'Ready for Pickup'].includes(order.order_status);
      const isCancelled = order.order_status === 'Cancelled';

      if (isCollected) {
        node1.classList.add('completed');
        if (conn12) conn12.classList.add('filled');
        node2.classList.add('completed');
        if (conn23) conn23.classList.add('filled');
        node3.classList.add('completed');

        if (callout) {
          callout.style.background = '#ECFDF5';
          callout.style.borderColor = '#A7F3D0';
          if (calloutIcon) calloutIcon.textContent = '🎉';
          if (calloutTitle) {
            calloutTitle.textContent = 'Order Collected • Meal Handed Over';
            calloutTitle.style.color = '#065F46';
          }
          if (calloutDesc) {
            calloutDesc.textContent = 'Your order has been verified and handed over by canteen staff. Enjoy your meal!';
            calloutDesc.style.color = '#047857';
          }
        }
      } else if (isVerified) {
        node1.classList.add('completed');
        if (conn12) conn12.classList.add('filled');
        node2.classList.add('completed');
        if (conn23) conn23.classList.add('filled');
        node3.classList.add('active');

        if (callout) {
          callout.style.background = '#FFFBEB';
          callout.style.borderColor = '#FDE68A';
          if (calloutIcon) calloutIcon.textContent = '✅';
          if (calloutTitle) {
            calloutTitle.textContent = 'QR Verified at Counter! Handover in Progress';
            calloutTitle.style.color = '#92400E';
          }
          if (calloutDesc) {
            calloutDesc.textContent = 'Counter staff has verified your pass. Please collect your food tray from the counter.';
            calloutDesc.style.color = '#B45309';
          }
        }
      } else if (isCancelled) {
        node1.classList.add('completed');
        if (callout) {
          callout.style.background = '#FEF2F2';
          callout.style.borderColor = '#FECACA';
          if (calloutIcon) calloutIcon.textContent = '❌';
          if (calloutTitle) {
            calloutTitle.textContent = 'Order Cancelled';
            calloutTitle.style.color = '#991B1B';
          }
          if (calloutDesc) {
            calloutDesc.textContent = 'This order was cancelled. Items have been returned to inventory.';
            calloutDesc.style.color = '#B91C1C';
          }
        }
      } else {
        // Stage 1 complete, Stage 2 active (Waiting for student to present QR at counter)
        node1.classList.add('completed');
        if (conn12) conn12.classList.add('filled');
        node2.classList.add('active');

        if (callout) {
          callout.style.background = '#FAF5FF';
          callout.style.borderColor = '#E9D5FF';
          if (calloutIcon) calloutIcon.textContent = '🎫';
          if (calloutTitle) {
            calloutTitle.textContent = 'Order Confirmed • Ready for Counter Pickup';
            calloutTitle.style.color = '#581C87';
          }
          if (calloutDesc) {
            calloutDesc.textContent = 'Pre-prepared meals are ready! Present the QR code below at the counter to collect your food.';
            calloutDesc.style.color = '#6B21A8';
          }
        }
      }
    }

    // Cancel Button visibility (only when still in initial Placed stage)
    const cancelBtn = document.getElementById('cancel-order-btn');
    if (cancelBtn) {
      cancelBtn.style.display = (order.order_status === 'Placed' || order.order_status === 'Confirmed') ? 'inline-block' : 'none';
      cancelBtn.onclick = () => this.cancelOrder(order.id);
    }
  },

  scrollToQR() {
    const qrContainer = document.getElementById('ticket-qr-container');
    if (!qrContainer) return;
    qrContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
    qrContainer.classList.add('qr-highlight-pulse');
    setTimeout(() => {
      qrContainer.classList.remove('qr-highlight-pulse');
    }, 3200);
    showToast('Present this QR pass to the canteen staff at the counter.', 'info');
  },

  async cancelOrder(orderId) {
    if (!confirm('Are you sure you want to cancel this order? Reserved items will be restored to inventory.')) return;
    try {
      const res = await API.post(`/api/orders/${orderId}/cancel`);
      if (res.success) {
        showToast('Order cancelled successfully.', 'info');
        this.pollOrderDetails(orderId);
      }
    } catch (e) {
      showToast(e.message || 'Error cancelling order.', 'error');
    }
  }
};
