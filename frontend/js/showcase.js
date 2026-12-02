/**
 * REC Canteen Connect - Interactive Product Showcase & Faculty Presentation Controller
 * Rajalakshmi Engineering College (REC), Chennai
 */

const ShowcaseApp = {
  products: [],
  currentIndex: 0,
  isPlaying: false,
  timer: null,
  intervalSeconds: 4,
  selectedCanteenId: 'all',

  async init() {
    this.setupKeyboardListeners();
    await this.loadCanteensDropdown();
    await this.loadProducts();
  },

  async loadCanteensDropdown() {
    try {
      const res = await API.get('/api/canteens');
      const select = document.getElementById('showcase-canteen-select');
      if (select && res.success && res.canteens) {
        select.innerHTML = '<option value="all">🌟 All Campus Signature Dishes (12 Canteens)</option>' +
          res.canteens.map(c => `<option value="${c.id}">🏫 ${c.name}</option>`).join('');
      }
    } catch (e) {
      console.warn('Failed to load canteens for showcase select:', e);
    }
  },

  async loadProducts() {
    try {
      let url = '/api/products/featured';
      if (this.selectedCanteenId && this.selectedCanteenId !== 'all') {
        url = `/api/canteens/${this.selectedCanteenId}`;
      }

      const res = await API.get(url);
      if (res.success) {
        if (this.selectedCanteenId === 'all') {
          this.products = res.products || [];
        } else {
          // Flatten canteen menu categories into single array of products
          let list = [];
          if (res.menu && res.menu.length > 0) {
            res.menu.forEach(cat => {
              if (cat.products) list.push(...cat.products);
            });
          }
          this.products = list.length > 0 ? list : (res.canteen?.products || []);
        }

        this.currentIndex = 0;
        this.renderCurrentProduct();
        this.renderThumbnails();
      }
    } catch (err) {
      console.error('Error loading showcase products:', err);
      showToast('Failed to load showcase products.', 'error');
    }
  },

  onCanteenChange(canteenId) {
    this.selectedCanteenId = canteenId;
    this.pause();
    this.loadProducts();
  },

  renderCurrentProduct() {
    if (!this.products || this.products.length === 0) {
      const container = document.getElementById('showcase-stage');
      if (container) {
        container.innerHTML = `
          <div class="card text-center" style="padding:48px 20px;">
            <h3>No products found for presentation</h3>
            <p class="text-muted">Select another canteen or reload the showcase.</p>
          </div>
        `;
      }
      return;
    }

    const p = this.products[this.currentIndex];
    const totalDishes = this.products.length;
    const currentDishIndex = this.currentIndex;

    // Update Counter (e.g. 4 / 16)
    const counterEl = document.getElementById('showcase-counter');
    if (counterEl) {
      counterEl.textContent = `${currentDishIndex + 1} / ${totalDishes}`;
    }

    // Dynamic progress formula: progress = (currentDishIndex + 1) / totalDishes * 100
    const progress = totalDishes > 0 ? ((currentDishIndex + 1) / totalDishes) * 100 : 0;

    // Update Progress Indicator Bar with dynamic width and glowing fill
    const progressFillEl = document.getElementById('showcase-progress-fill') || document.getElementById('showcase-progress-bar');
    if (progressFillEl) {
      progressFillEl.style.width = `${progress}%`;
      const progressLine = progressFillEl.parentElement;
      if (progressLine) {
        progressLine.setAttribute('aria-valuenow', Math.round(progress));
      }
    }

    // Update Stage Elements
    const imgEl = document.getElementById('showcase-img');
    const badgeDietEl = document.getElementById('showcase-diet-badge');
    const canteenEl = document.getElementById('showcase-canteen-tag');
    const titleEl = document.getElementById('showcase-title');
    const descEl = document.getElementById('showcase-desc');
    const priceEl = document.getElementById('showcase-price');
    const stockEl = document.getElementById('showcase-stock');
    const menuLinkEl = document.getElementById('showcase-menu-link');

    if (imgEl) {
      imgEl.style.opacity = '0';
      imgEl.style.transform = 'scale(0.96)';
      setTimeout(() => {
        imgEl.src = p.image_url || '/images/food/default.jpg';
        imgEl.alt = p.name;
        imgEl.style.opacity = '1';
        imgEl.style.transform = 'scale(1)';
      }, 150);
    }

    if (badgeDietEl) {
      badgeDietEl.className = p.is_veg ? 'dietary-badge veg' : 'dietary-badge non-veg';
      badgeDietEl.innerHTML = `<span class="diet-dot"></span> ${p.is_veg ? 'Pure Veg' : 'Non-Veg / Egg'}`;
    }

    if (canteenEl) {
      canteenEl.textContent = p.canteen_name ? `🏫 ${p.canteen_name}` : '🏫 Campus Outlet';
    }

    if (titleEl) titleEl.textContent = p.name;
    if (descEl) descEl.textContent = p.description || 'Prepared fresh upon student pre-order using high-grade quality ingredients.';
    if (priceEl) priceEl.textContent = formatINR(p.discount_price || p.price);
    
    if (stockEl) {
      const stock = p.stock_quantity ?? 50;
      stockEl.innerHTML = stock > 0 ? 
        `<span style="color:#059669; font-weight:700;">● Available in Live Stock (${stock} units)</span>` : 
        `<span style="color:#DC2626; font-weight:700;">● Temporarily Sold Out</span>`;
    }

    if (menuLinkEl && p.canteen_id) {
      menuLinkEl.href = `/canteens/${p.canteen_id}`;
    }

    this.highlightActiveThumbnail();
  },

  renderThumbnails() {
    const strip = document.getElementById('showcase-thumbnails-strip');
    if (!strip) return;

    strip.innerHTML = this.products.map((p, idx) => `
      <button type="button" class="showcase-thumb-item ${idx === this.currentIndex ? 'active' : ''}" 
              onclick="ShowcaseApp.jumpTo(${idx})" title="${p.name}">
        <img src="${p.image_url || '/images/food/default.jpg'}" alt="${p.name}" />
        <div class="thumb-title">${p.name}</div>
      </button>
    `).join('');
  },

  highlightActiveThumbnail() {
    const thumbs = document.querySelectorAll('.showcase-thumb-item');
    thumbs.forEach((el, idx) => {
      if (idx === this.currentIndex) {
        el.classList.add('active');
        el.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'center' });
      } else {
        el.classList.remove('active');
      }
    });
  },

  next() {
    if (this.products.length <= 1) return;
    this.currentIndex = (this.currentIndex + 1) % this.products.length;
    this.renderCurrentProduct();
  },

  prev() {
    if (this.products.length <= 1) return;
    this.currentIndex = (this.currentIndex - 1 + this.products.length) % this.products.length;
    this.renderCurrentProduct();
  },

  jumpTo(index) {
    if (index >= 0 && index < this.products.length) {
      this.currentIndex = index;
      this.renderCurrentProduct();
    }
  },

  togglePlay() {
    if (this.isPlaying) {
      this.pause();
    } else {
      this.play();
    }
  },

  play() {
    this.isPlaying = true;
    const btn = document.getElementById('showcase-play-btn');
    if (btn) {
      btn.innerHTML = '⏸ Pause Slideshow';
      btn.classList.add('btn-secondary');
      btn.classList.remove('btn-outline');
    }
    showToast('Auto slideshow started (4s timer)', 'info');

    if (this.timer) clearInterval(this.timer);
    this.timer = setInterval(() => {
      this.next();
    }, this.intervalSeconds * 1000);
  },

  pause() {
    this.isPlaying = false;
    const btn = document.getElementById('showcase-play-btn');
    if (btn) {
      btn.innerHTML = '▶ Play Slideshow';
      btn.classList.remove('btn-secondary');
      btn.classList.add('btn-outline');
    }
    if (this.timer) {
      clearInterval(this.timer);
      this.timer = null;
    }
  },

  async addCurrentToCart(buttonEl) {
    if (!this.products || this.products.length === 0) return;
    const p = this.products[this.currentIndex];
    if (!p) return;

    const btn = buttonEl || document.getElementById('showcase-add-cart-btn');

    // Prevent adding out-of-stock items
    const stock = p.stock_quantity ?? 50;
    if (stock <= 0 || p.is_sold_out) {
      if (typeof showToast === 'function') {
        showToast(`Sorry, "${p.name}" is currently out of stock.`, 'warning');
      }
      return;
    }

    try {
      if (typeof Cart !== 'undefined') {
        const itemData = {
          id: p.id,
          product_id: p.id,
          name: p.name,
          price: parseFloat(p.discount_price || p.price) || 0,
          image_url: p.image_url || '/images/food/default.jpg',
          canteen_id: p.canteen_id,
          canteen_name: p.canteen_name || (document.getElementById('showcase-canteen-tag')?.textContent?.replace('🏫 ', '').trim()) || 'Campus Canteen',
          stock_quantity: stock,
          is_sold_out: false
        };
        await Cart.addItem(itemData, 1, btn);
      } else {
        if (typeof showToast === 'function') {
          showToast('Added to cart successfully!', 'success');
        }
      }
    } catch (err) {
      if (typeof showToast === 'function') {
        showToast(err.message || 'Could not add to cart', 'error');
      }
    }
  },

  setupKeyboardListeners() {
    window.addEventListener('keydown', (e) => {
      // Ignore if user is typing in an input
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;

      if (e.key === 'ArrowRight' || e.key === 'PageDown') {
        e.preventDefault();
        this.next();
      } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
        e.preventDefault();
        this.prev();
      } else if (e.key === ' ') {
        e.preventDefault();
        this.togglePlay();
      } else if (e.key.toLowerCase() === 'a') {
        e.preventDefault();
        this.addCurrentToCart();
      }
    });
  }
};

document.addEventListener('DOMContentLoaded', () => {
  ShowcaseApp.init();
});
