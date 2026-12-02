/**
 * REC Canteen Connect - Administrative Portal Controller
 * Strictly Protected - Authorized REC Administrators Only
 */

const AdminApp = {
  // 1. DASHBOARD INIT
  async initDashboard() {
    await this.loadDashboardMetrics();
    // Auto-refresh every 8 seconds for live counter updates
    setInterval(() => this.loadDashboardMetrics(), 8000);
  },

  async loadDashboardMetrics() {
    try {
      const res = await API.get('/api/admin/dashboard');
      if (!res.success) return;

      const m = res.metrics;
      this.setMetric('metric-total-orders', m.today_orders);
      this.setMetric('metric-preparing-orders', m.preparing_orders);
      this.setMetric('metric-ready-orders', m.ready_orders);
      this.setMetric('metric-today-sales', formatINR(m.today_verified_sales));
      this.setMetric('metric-pending-payments', m.today_pending_payments);
      this.setMetric('metric-low-stock-count', m.low_stock_count);

      // Render Canteen Sales Table
      const canteenTable = document.getElementById('dashboard-canteen-sales-body');
      if (canteenTable && res.sales_by_canteen) {
        canteenTable.innerHTML = res.sales_by_canteen.map(c => `
          <tr>
            <td><strong>${c.canteen_name}</strong></td>
            <td><span class="badge badge-purple">REC-${c.canteen_code}</span></td>
            <td>${c.order_count}</td>
            <td style="font-weight:700; color:var(--rec-primary);">${formatINR(c.revenue)}</td>
          </tr>
        `).join('');
      }

      // Render Top Selling Items
      const topItemsList = document.getElementById('dashboard-top-items-body');
      if (topItemsList && res.top_selling_items) {
        topItemsList.innerHTML = res.top_selling_items.map((item, idx) => `
          <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 0; border-bottom:1px solid var(--rec-border);">
            <div style="display:flex; align-items:center; gap:8px;">
              <span class="badge badge-gold">#${idx + 1}</span>
              <span style="font-weight:600;">${item.name}</span>
            </div>
            <div>
              <span style="font-weight:700; color:var(--rec-primary);">${item.quantity_sold} sold</span>
              <span style="font-size:0.8rem; color:var(--rec-text-muted); margin-left:8px;">(${formatINR(item.revenue)})</span>
            </div>
          </div>
        `).join('');
      }

    } catch (e) {
      console.warn('Dashboard fetch error:', e);
    }
  },

  setMetric(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  },

  // 2. ORDER MANAGEMENT
  async initOrdersPage() {
    this.loadOrders();
    const canteenSelect = document.getElementById('admin-order-canteen-filter');
    if (canteenSelect) {
      const res = await API.get('/api/admin/canteens');
      if (res.success && res.canteens) {
        canteenSelect.innerHTML = `<option value="">All Canteens</option>` + 
          res.canteens.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
      }
    }
  },

  async loadOrders() {
    const tableBody = document.getElementById('admin-orders-table-body');
    if (!tableBody) return;

    const canteenId = document.getElementById('admin-order-canteen-filter')?.value || '';
    const status = document.getElementById('admin-order-status-filter')?.value || '';
    const payment = document.getElementById('admin-order-payment-filter')?.value || '';
    const search = document.getElementById('admin-order-search')?.value || '';

    try {
      const res = await API.get('/api/admin/orders', {
        canteen_id: canteenId,
        status: status,
        payment_status: payment,
        search: search
      });

      if (!res.success || !res.orders) return;

      // Handle Pending Real UPI Verifications Card
      const pendingUpiOrders = res.orders.filter(o => o.payment_status === 'Pending' && !o.is_demo);
      const pendingContainer = document.getElementById('admin-pending-upi-container');
      const pendingCount = document.getElementById('admin-pending-upi-count');
      const pendingBody = document.getElementById('admin-pending-upi-body');

      if (pendingContainer && pendingBody) {
        if (pendingUpiOrders.length > 0) {
          pendingContainer.style.display = 'block';
          if (pendingCount) pendingCount.textContent = pendingUpiOrders.length;
          pendingBody.innerHTML = pendingUpiOrders.map(o => `
            <div style="display:flex; justify-content:space-between; align-items:center; padding:12px 14px; border-bottom:1px solid #FEF3C7; flex-wrap:wrap; gap:10px;">
              <div>
                <div style="font-weight:800; color:#4C1D95; font-size:0.95rem;">
                  Order #${o.order_number}
                  <span class="badge badge-purple" style="font-size:0.75rem; margin-left:6px;">${o.canteen_name}</span>
                </div>
                <div style="font-size:0.83rem; color:#374151; margin-top:2px;">
                  Student: <strong>${o.student_name}</strong> (${o.student_id || o.student_email})
                </div>
                <div style="font-size:0.83rem; color:#B45309; font-weight:700; margin-top:4px;">
                  Status: <span class="badge badge-warning">Pending Verification</span>
                  <span style="color:#6B7280; font-size:0.75rem; margin-left:8px;">(${formatDateTime(o.created_at)})</span>
                </div>
              </div>
              <div style="display:flex; align-items:center; gap:14px;">
                <div style="text-align:right;">
                  <div style="font-size:1.25rem; font-weight:900; color:#4C1D95;">${formatINR(o.total_amount)}</div>
                  <div style="font-size:0.72rem; color:#92400E; font-weight:700;">FamApp: Bharath S (9962836947@fam)</div>
                </div>
                <div style="display:flex; gap:6px;">
                  <button onclick="AdminApp.verifyUpiPayment(${o.id}, 'approve')" class="btn btn-sm" style="background:#10B981; color:#FFF; font-weight:800; border:none; padding:7px 14px; border-radius:6px; font-size:0.82rem; cursor:pointer;">
                    ✓ Approve & Confirm
                  </button>
                  <button onclick="AdminApp.verifyUpiPayment(${o.id}, 'reject')" class="btn btn-sm" style="background:#EF4444; color:#FFF; font-weight:800; border:none; padding:7px 12px; border-radius:6px; font-size:0.82rem; cursor:pointer;">
                    ✗ Reject
                  </button>
                </div>
              </div>
            </div>
          `).join('');
        } else {
          pendingContainer.style.display = 'none';
        }
      }

      if (res.orders.length === 0) {
        tableBody.innerHTML = `<tr><td colspan="8" class="text-center text-muted" style="padding:40px;">No matching orders found.</td></tr>`;
        return;
      }

      tableBody.innerHTML = res.orders.map(o => {
        const tokenBadge = o.token ? `<span class="badge badge-gold" style="font-size:0.85rem;">${o.token}</span>` : '<span style="color:#D97706; font-size:0.78rem; font-weight:700;">⏳ Awaiting Approval</span>';
        const typeBadge = o.is_demo ? `<span class="badge badge-gold" style="font-size:0.68rem; margin-left:4px;">DEMO</span>` : `<span class="badge badge-purple" style="font-size:0.68rem; margin-left:4px;">FamApp UPI</span>`;
        const itemsSummary = o.items.map(i => `${i.product_name} (×${i.quantity})`).join(', ');

        const quickActionButtons = (o.payment_status === 'Pending' && !o.is_demo) ? `
          <div style="display:flex; gap:4px; margin-top:6px;">
            <button onclick="AdminApp.verifyUpiPayment(${o.id}, 'approve')" class="btn btn-sm" style="background:#10B981; color:#fff; padding:3px 8px; font-size:0.72rem; border:none; border-radius:4px; font-weight:700; cursor:pointer;" title="Verify & Confirm Order">✓ Approve</button>
            <button onclick="AdminApp.verifyUpiPayment(${o.id}, 'reject')" class="btn btn-sm" style="background:#EF4444; color:#fff; padding:3px 8px; font-size:0.72rem; border:none; border-radius:4px; font-weight:700; cursor:pointer;" title="Reject Payment">✗ Reject</button>
          </div>
        ` : '';

        return `
          <tr>
            <td><strong>${o.order_number}</strong>${typeBadge}</td>
            <td>${tokenBadge}</td>
            <td>
              <div style="font-weight:600;">${o.student_name}</div>
              <div style="font-size:0.75rem; color:var(--rec-text-muted);">${o.student_id || o.student_email}</div>
            </td>
            <td><span class="badge badge-purple">${o.canteen_name}</span></td>
            <td style="max-width:220px; font-size:0.85rem;">${itemsSummary}</td>
            <td style="font-weight:700; color:var(--rec-primary);">${formatINR(o.total_amount)}</td>
            <td>
              <select class="status-select" onchange="AdminApp.updatePaymentStatus(${o.id}, this.value)">
                <option value="Paid" ${o.payment_status === 'Paid' ? 'selected' : ''}>Paid</option>
                <option value="Pending" ${o.payment_status === 'Pending' ? 'selected' : ''}>Pending</option>
                <option value="Failed" ${o.payment_status === 'Failed' ? 'selected' : ''}>Failed</option>
              </select>
              ${quickActionButtons}
            </td>
            <td>
              <select class="status-select" onchange="AdminApp.updateOrderStatus(${o.id}, this.value)" style="background:var(--rec-primary-soft); color:var(--rec-primary); font-weight:700;">
                <option value="Placed" ${o.order_status === 'Placed' ? 'selected' : ''}>Order Confirmed</option>
                <option value="PENDING_VERIFICATION" ${o.order_status === 'PENDING_VERIFICATION' ? 'selected' : ''}>Awaiting UPI Verification</option>
                <option value="Verified" ${o.order_status === 'Verified' ? 'selected' : ''}>Verified at Counter</option>
                <option value="Collected" ${(o.order_status === 'Collected' || o.order_status === 'Completed') ? 'selected' : ''}>Order Collected</option>
                <option value="Cancelled" ${o.order_status === 'Cancelled' ? 'selected' : ''}>Cancelled</option>
              </select>
            </td>
          </tr>
        `;
      }).join('');
    } catch (e) {
      console.error(e);
    }
  },

  async verifyUpiPayment(orderId, action) {
    const actionLabel = action === 'approve' ? 'APPROVE and confirm' : 'REJECT and cancel';
    if (!confirm(`Are you sure you want to ${actionLabel} payment for Order #${orderId}?`)) return;

    try {
      const res = await API.post(`/api/admin/orders/${orderId}/verify-payment`, {
        action: action,
        notes: `Staff confirmed in admin ledger (${action})`
      });

      if (res.success) {
        showToast(res.message || `Payment ${action === 'approve' ? 'approved' : 'rejected'}.`, 'success');
        await this.loadOrders();
      } else {
        showToast(res.error || 'Payment verification failed.', 'error');
      }
    } catch (err) {
      showToast(err.message || 'Payment verification failed.', 'error');
    }
  },

  async updateOrderStatus(orderId, newStatus) {
    try {
      const res = await API.post(`/api/admin/orders/${orderId}/status`, { status: newStatus });
      if (res.success) {
        showToast(`Order status updated to '${newStatus}'`, 'success');
      }
    } catch (err) {
      showToast(err.message || 'Status update failed.', 'error');
      this.loadOrders();
    }
  },

  async updatePaymentStatus(orderId, paymentStatus) {
    try {
      const res = await API.post(`/api/admin/orders/${orderId}/payment`, { payment_status: paymentStatus });
      if (res.success) {
        showToast(`Payment marked as '${paymentStatus}'`, 'success');
      }
    } catch (err) {
      showToast(err.message || 'Payment update failed.', 'error');
      this.loadOrders();
    }
  },

  // 3. INVENTORY MANAGEMENT
  async initInventoryPage() {
    this.loadInventory();
  },

  async loadInventory() {
    const tableBody = document.getElementById('admin-inventory-table-body');
    if (!tableBody) return;

    try {
      const res = await API.get('/api/admin/inventory');
      if (!res.success || !res.inventory) return;

      tableBody.innerHTML = res.inventory.map(item => {
        let statusBadge = `<span class="badge badge-success">Optimal</span>`;
        if (item.is_sold_out || item.stock <= 0) {
          statusBadge = `<span class="badge badge-danger">Out of Stock</span>`;
        } else if (item.is_low_stock) {
          statusBadge = `<span class="badge badge-warning">Low Stock</span>`;
        }

        return `
          <tr>
            <td>
              <div style="font-weight:700;">${item.name}</div>
              <div style="font-size:0.75rem; color:var(--rec-text-muted);">${item.category_name}</div>
            </td>
            <td><span class="badge badge-purple">${item.canteen_name}</span></td>
            <td><strong>${formatINR(item.effective_price)}</strong></td>
            <td>
              <span style="font-size:1.1rem; font-weight:800; color:${item.stock <= 10 ? '#DC2626' : '#16A34A'};">
                ${item.stock}
              </span>
            </td>
            <td>${item.is_low_stock ? '≤ 10' : '10'}</td>
            <td>${statusBadge}</td>
            <td>
              <button onclick="AdminApp.openRestockModal(${item.id}, '${item.name}', ${item.stock})" class="btn btn-outline btn-sm">
                + Restock
              </button>
            </td>
          </tr>
        `;
      }).join('');
    } catch (e) {
      console.error(e);
    }
  },

  openRestockModal(productId, productName, currentStock) {
    const modal = document.getElementById('restock-modal');
    if (!modal) return;

    document.getElementById('restock-product-id').value = productId;
    document.getElementById('restock-product-name').textContent = productName;
    document.getElementById('restock-current-stock').textContent = currentStock;
    document.getElementById('restock-qty-input').value = '25';

    modal.classList.add('active');
  },

  closeRestockModal() {
    const modal = document.getElementById('restock-modal');
    if (modal) modal.classList.remove('active');
  },

  async submitRestock() {
    const productId = document.getElementById('restock-product-id').value;
    const qty = parseInt(document.getElementById('restock-qty-input').value, 10);

    if (!productId || isNaN(qty) || qty <= 0) {
      showToast('Please enter a valid restock quantity.', 'warning');
      return;
    }

    try {
      const res = await API.post('/api/admin/inventory/restock', {
        product_id: parseInt(productId, 10),
        quantity: qty
      });

      if (res.success) {
        showToast(res.message, 'success');
        this.closeRestockModal();
        this.loadInventory();
      }
    } catch (err) {
      showToast(err.message || 'Restock failed.', 'error');
    }
  },

  // 4. SCANNER VERIFICATION & ORDER FULFILMENT
  currentVerifiedOrder: null,

  renderOrderCardHTML(o) {
    // Determine status badge color
    let statusBadgeClass = 'badge-purple';
    if (o.order_status === 'Placed' || o.order_status === 'Confirmed') statusBadgeClass = 'badge-info';
    else if (o.order_status === 'Verified') statusBadgeClass = 'badge-gold';
    else if (o.order_status === 'Collected' || o.order_status === 'Completed') statusBadgeClass = 'badge-success';
    else if (o.order_status === 'Cancelled') statusBadgeClass = 'badge-danger';

    // Determine payment badge
    let paymentBadgeClass = 'badge-warning';
    if (o.payment_status === 'Paid') paymentBadgeClass = 'badge-success';
    else if (o.payment_status?.includes('Demo') || o.payment_method === 'UPI_DEMO' || o.payment_method === 'FACULTY_DEMO') paymentBadgeClass = 'badge-gold';

    // Status Action Buttons - 3-Stage Workflow: Placed -> Verified -> Collected
    let actionButtonsHTML = '';
    if (o.order_status === 'Placed' || o.order_status === 'Confirmed') {
      actionButtonsHTML = `
        <button type="button" onclick="AdminApp.updateStatusFromScanner(${o.id}, 'Verified')" class="btn btn-primary btn-md" style="font-weight:800; flex:1.3; background:#6D28D9;">
          🔍 1. Verify Order at Counter
        </button>
        <button type="button" onclick="AdminApp.updateStatusFromScanner(${o.id}, 'Collected')" class="btn btn-success btn-md" style="font-weight:800; flex:1.3;">
          📦 2. Confirm Handover & Food Collected ✓
        </button>
        <button type="button" onclick="AdminApp.updateStatusFromScanner(${o.id}, 'Cancelled')" class="btn btn-danger btn-sm" style="flex:0.7;">
          ❌ Cancel
        </button>
      `;
    } else if (o.order_status === 'Verified') {
      actionButtonsHTML = `
        <div style="width:100%; margin-bottom:12px; background:#F5F3FF; border:1.5px solid #C4B5FD; padding:12px 16px; border-radius:10px; color:#5B21B6; font-weight:700; font-size:0.92rem; display:flex; align-items:center; gap:8px;">
          <span>✅</span> <span>Order Verified at Counter! Hand over meal tray to student.</span>
        </div>
        <div style="display:flex; gap:10px; width:100%;">
          <button type="button" onclick="AdminApp.updateStatusFromScanner(${o.id}, 'Collected')" class="btn btn-success btn-lg" style="font-weight:900; font-size:1.08rem; flex:2; box-shadow:0 4px 16px rgba(16, 185, 129, 0.35); padding:12px 18px;">
            📦 Confirm Food Handover & Mark Collected ✓
          </button>
          <button type="button" onclick="AdminApp.updateStatusFromScanner(${o.id}, 'Cancelled')" class="btn btn-danger btn-sm" style="flex:0.6;">
            ❌ Cancel
          </button>
        </div>
      `;
    } else if (['Accepted', 'Preparing', 'Ready for Pickup'].includes(o.order_status)) {
      actionButtonsHTML = `
        <button type="button" onclick="AdminApp.updateStatusFromScanner(${o.id}, 'Collected')" class="btn btn-success btn-lg" style="font-weight:900; font-size:1.08rem; width:100%; box-shadow:0 4px 16px rgba(16, 185, 129, 0.35); padding:12px 18px;">
          📦 Confirm Food Handover & Mark Collected ✓
        </button>
      `;
    } else if (o.order_status === 'Collected' || o.order_status === 'Completed') {
      actionButtonsHTML = `
        <div style="width:100%; text-align:center; padding:14px; background:#ECFDF5; border:1.5px solid #10B981; border-radius:var(--radius-md); color:#065F46; font-weight:800; font-size:1rem; display:flex; align-items:center; justify-content:center; gap:8px;">
          <span>🎉</span> <span>Order Fulfilled & Handed Over to Student</span>
        </div>
      `;
    } else if (o.order_status === 'Cancelled') {
      actionButtonsHTML = `
        <div style="width:100%; text-align:center; padding:12px; background:#FEF2F2; border:1px solid #EF4444; border-radius:var(--radius-md); color:#991B1B; font-weight:700;">
          ❌ Order Cancelled (Physical Inventory Restored)
        </div>
      `;
    }

    return `
      <div class="card" style="background:#FFFFFF; border:2px solid var(--rec-primary); border-radius:var(--radius-lg); padding:24px; box-shadow:0 12px 32px rgba(109, 40, 217, 0.15); animation:fadeIn 0.3s ease;">
        
        <!-- Header Banner with Token & Badges -->
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:16px; border-bottom:1.5px dashed var(--rec-border); padding-bottom:14px;">
          <div style="display:flex; align-items:center; gap:10px;">
            <span class="badge badge-gold" style="font-size:1.25rem; font-weight:900; padding:6px 16px; letter-spacing:0.5px;">
              🎫 ${o.token || o.order_number}
            </span>
            ${o.is_demo ? '<span class="badge badge-purple" style="font-size:0.75rem;">FACULTY DEMO</span>' : ''}
          </div>
          <div style="display:flex; gap:8px; align-items:center;">
            <span class="badge ${paymentBadgeClass}" style="font-size:0.85rem; padding:5px 12px;">
              💳 ${o.payment_status}
            </span>
            <span class="badge ${statusBadgeClass}" id="order-card-status-badge" style="font-size:0.85rem; padding:5px 12px;">
              ${o.order_status}
            </span>
          </div>
        </div>

        <!-- Warning / Notice Banners -->
        ${o.is_already_collected ? `
          <div style="margin-bottom:16px; background:#FEF3C7; border:1px solid #F59E0B; color:#92400E; padding:12px 16px; border-radius:8px; font-size:0.9rem; display:flex; align-items:center; gap:8px;">
            <span>⚠️</span> <span><strong>Notice:</strong> This order was already marked as Collected/Completed. Verify student identity before second handover.</span>
          </div>
        ` : ''}

        ${o.is_cancelled ? `
          <div style="margin-bottom:16px; background:#FEE2E2; border:1px solid #EF4444; color:#991B1B; padding:12px 16px; border-radius:8px; font-size:0.9rem; display:flex; align-items:center; gap:8px;">
            <span>❌</span> <span><strong>Warning:</strong> This order was cancelled. Physical inventory has been restored.</span>
          </div>
        ` : ''}

        <!-- Order & Student Meta Grid -->
        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap:14px; background:var(--rec-surface-alt, #F8FAFC); padding:16px; border-radius:var(--radius-md); margin-bottom:18px; border:1px solid var(--rec-border);">
          <div>
            <div style="font-size:0.75rem; text-transform:uppercase; font-weight:700; color:#64748B;">Student Details</div>
            <div style="font-weight:800; font-size:1rem; color:var(--rec-text-primary); margin-top:2px;">
              ${o.student_name}
            </div>
            <div style="font-size:0.8rem; color:#64748B;">
              ${o.student_id ? 'Roll: ' + o.student_id : ''} ${o.student_department ? '• ' + o.student_department : ''}
            </div>
          </div>

          <div>
            <div style="font-size:0.75rem; text-transform:uppercase; font-weight:700; color:#64748B;">Campus Canteen</div>
            <div style="font-weight:800; font-size:1rem; color:var(--rec-primary); margin-top:2px;">
              ${o.canteen_name}
            </div>
            <div style="font-size:0.8rem; color:#64748B;">
              ${o.canteen_location || 'Campus Counter'}
            </div>
          </div>

          <div>
            <div style="font-size:0.75rem; text-transform:uppercase; font-weight:700; color:#64748B;">Order Metadata</div>
            <div style="font-size:0.85rem; color:var(--rec-text-primary); margin-top:2px;">
              Order: <strong>${o.order_number}</strong>
            </div>
            <div style="font-size:0.8rem; color:#64748B;">
              Placed: ${formatDateTime(o.created_at)}
            </div>
          </div>
        </div>

        <!-- Ordered Products List -->
        <div style="margin-bottom:18px;">
          <div style="font-weight:800; font-size:0.95rem; color:var(--rec-primary); margin-bottom:10px; display:flex; justify-content:space-between; align-items:center;">
            <span>🍽️ Ordered Dishes & Quantities (${o.items?.length || 0} items)</span>
            <span style="font-size:0.8rem; color:#64748B;">Est. Prep: ~${o.estimated_prep_minutes || 10} mins</span>
          </div>

          <div style="border:1px solid var(--rec-border); border-radius:var(--radius-md); overflow:hidden;">
            <table style="width:100%; border-collapse:collapse; font-size:0.9rem;">
              <thead>
                <tr style="background:#F1F5F9; border-bottom:1px solid var(--rec-border); text-align:left; color:#475569;">
                  <th style="padding:10px 14px;">Item Description</th>
                  <th style="padding:10px 14px; text-align:center;">Qty</th>
                  <th style="padding:10px 14px; text-align:right;">Unit Price</th>
                  <th style="padding:10px 14px; text-align:right;">Subtotal</th>
                </tr>
              </thead>
              <tbody>
                ${(o.items || []).map(i => `
                  <tr style="border-bottom:1px solid var(--rec-border); background:#FFFFFF;">
                    <td style="padding:10px 14px; font-weight:700; color:var(--rec-text-primary);">
                      ${i.product_name}
                    </td>
                    <td style="padding:10px 14px; text-align:center; font-weight:800;">
                      <span class="badge badge-purple" style="font-size:0.85rem;">× ${i.quantity}</span>
                    </td>
                    <td style="padding:10px 14px; text-align:right; color:#64748B;">
                      ${formatINR(i.unit_price)}
                    </td>
                    <td style="padding:10px 14px; text-align:right; font-weight:800; color:var(--rec-text-primary);">
                      ${formatINR(i.subtotal)}
                    </td>
                  </tr>
                `).join('')}
              </tbody>
              <tfoot>
                <tr style="background:#FAF5FF; font-weight:800;">
                  <td colspan="3" style="padding:12px 14px; text-align:right; font-size:1rem; color:var(--rec-primary);">
                    Total Payable:
                  </td>
                  <td style="padding:12px 14px; text-align:right; font-size:1.25rem; font-weight:900; color:var(--rec-primary);">
                    ${formatINR(o.total_amount)}
                  </td>
                </tr>
              </tfoot>
            </table>
          </div>
        </div>

        <!-- Special Pickup Notes if provided -->
        ${o.pickup_notes ? `
          <div style="background:#EFF6FF; border-left:4px solid #3B82F6; padding:10px 14px; border-radius:4px; margin-bottom:18px; font-size:0.85rem; color:#1E3A8A;">
            <strong>📝 Student Pickup Instructions:</strong> "${o.pickup_notes}"
          </div>
        ` : ''}

        <!-- Interactive Admin Lifecycle Actions -->
        <div style="margin-top:20px;">
          <div style="font-size:0.8rem; text-transform:uppercase; font-weight:800; color:#64748B; margin-bottom:8px;">
            Order Lifecycle Actions
          </div>
          <div id="order-card-actions-row" style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:12px;">
            ${actionButtonsHTML}
          </div>

          <!-- Secondary Actions (Scan Next / View Receipt) -->
          <div style="display:flex; gap:10px; flex-wrap:wrap; border-top:1px dashed var(--rec-border); padding-top:14px; align-items:center; justify-content:space-between;">
            <button type="button" onclick="QRScanner.scanNextOrder()" class="btn btn-outline btn-md" style="font-weight:700;">
              ⚡ Scan Next Order
            </button>
            <a href="/receipt/${o.id}" target="_blank" class="btn btn-secondary btn-sm" style="display:inline-flex; align-items:center; gap:6px;">
              <span>🖨️</span> <span>Official Receipt Pass &rarr;</span>
            </a>
          </div>
        </div>

      </div>
    `;
  },

  async verifyToken(rawToken) {
    const resultBox = document.getElementById('scanner-result-box');
    if (!resultBox) return;

    resultBox.style.display = 'block';
    resultBox.innerHTML = `
      <div class="card text-center" style="padding:32px; background:#FFFFFF;">
        <div class="spinner" style="margin:0 auto 12px; width:36px; height:36px; border-width:3px;"></div>
        <h3 style="color:var(--rec-primary); font-size:1.1rem; margin-bottom:4px;">Retrieving Verified Order...</h3>
        <p class="text-muted" style="font-size:0.85rem;">Validating token in PostgreSQL database</p>
      </div>
    `;

    try {
      const res = await API.post('/api/admin/scanner/verify', { qr_data: rawToken });
      if (res.success && res.order) {
        this.currentVerifiedOrder = res.order;
        resultBox.innerHTML = this.renderOrderCardHTML(res.order);
        showToast('Valid QR Code verified successfully!', 'success');
        
        // Scroll order card into view smoothly
        resultBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      } else {
        throw new Error(res.error || 'Failed to verify token.');
      }
    } catch (err) {
      resultBox.innerHTML = `
        <div class="card" style="background:#FEF2F2; border:1.5px solid #EF4444; color:#991B1B; padding:24px; border-radius:var(--radius-lg); text-align:center; box-shadow:0 8px 24px rgba(239, 68, 68, 0.15);">
          <div style="font-size:2.4rem; margin-bottom:8px;">❌</div>
          <h3 style="color:#B91C1C; margin-bottom:6px; font-weight:800;">Order Verification Failed</h3>
          <p style="font-size:0.92rem; margin-bottom:16px; max-width:480px; margin-left:auto; margin-right:auto;">
            ${err.message || 'The scanned QR code or token does not match any valid campus order.'}
          </p>
          <div style="display:flex; gap:10px; justify-content:center; flex-wrap:wrap;">
            <button type="button" onclick="QRScanner.scanNextOrder()" class="btn btn-primary btn-sm">
              📷 Scan Next QR Pass
            </button>
            <button type="button" onclick="QRScanner.focusManualInput()" class="btn btn-outline btn-sm" style="color:#991B1B; border-color:#EF4444;">
              ⌨️ Re-enter Token Manually
            </button>
          </div>
        </div>
      `;
      showToast(err.message || 'Token verification failed.', 'error');
    }
  },

  async updateStatusFromScanner(orderId, newStatus) {
    try {
      const res = await API.post(`/api/admin/orders/${orderId}/status`, { status: newStatus });
      if (res.success && res.order) {
        showToast(`Order status updated to: ${newStatus}!`, 'success');
        if (typeof QRScanner !== 'undefined' && QRScanner.playScanBeep) {
          QRScanner.playScanBeep();
        }

        // Re-render the order card in place with updated status and actions
        this.currentVerifiedOrder = res.order;
        const resultBox = document.getElementById('scanner-result-box');
        if (resultBox) {
          resultBox.innerHTML = this.renderOrderCardHTML(res.order);
        }

        // If on orders page, reload table too
        if (typeof this.loadOrders === 'function') {
          this.loadOrders();
        }
      } else {
        throw new Error(res.error || 'Failed to update status.');
      }
    } catch (err) {
      showToast(err.message || 'Status update failed.', 'error');
    }
  },

  // Centered Quick Scanner Modal (usable on Dashboard or Orders page)
  openScannerModal() {
    let modal = document.getElementById('admin-quick-scanner-modal');
    if (!modal) {
      modal = document.createElement('div');
      modal.id = 'admin-quick-scanner-modal';
      modal.className = 'modal-overlay active';
      modal.innerHTML = `
        <div class="modal-content" style="max-width:540px; padding:24px;">
          <div class="modal-header">
            <h3 class="modal-title" style="display:flex; align-items:center; gap:8px;">
              <span>📷</span> <span>Scan Order QR Pass</span>
            </h3>
            <button type="button" onclick="AdminApp.closeScannerModal()" class="modal-close">&times;</button>
          </div>
          <div class="modal-body" style="padding-top:14px;">
            <div id="modal-qr-reader" style="width:100%; height:260px; background:#0B081E; border-radius:12px; overflow:hidden; position:relative; margin-bottom:16px;"></div>
            <div class="manual-input-group" style="margin-bottom:12px;">
              <input type="text" id="modal-manual-token" class="form-control" placeholder="Enter Token: e.g. REC-BB-023" style="font-size:0.9rem;" />
              <button type="button" onclick="AdminApp.verifyToken(document.getElementById('modal-manual-token').value)" class="btn btn-primary btn-sm">Verify</button>
            </div>
            <div id="modal-scanner-result" style="display:none; margin-top:12px;"></div>
          </div>
          <div class="modal-footer" style="display:flex; justify-content:space-between; align-items:center;">
            <a href="/admin/scanner" class="btn btn-outline btn-sm">Full Scanner Console &rarr;</a>
            <button type="button" onclick="AdminApp.closeScannerModal()" class="btn btn-secondary btn-sm">Close</button>
          </div>
        </div>
      `;
      document.body.appendChild(modal);
    } else {
      modal.classList.add('active');
    }

    // Start modal camera
    if (typeof Html5Qrcode !== 'undefined') {
      if (this.modalQrScanner) {
        try { this.modalQrScanner.stop(); } catch (e) {}
      }
      this.modalQrScanner = new Html5Qrcode('modal-qr-reader');
      this.modalQrScanner.start(
        { facingMode: 'environment' },
        { fps: 15, qrbox: { width: 200, height: 200 }, aspectRatio: 1.0 },
        (decodedText) => {
          if (typeof QRScanner !== 'undefined' && QRScanner.playScanBeep) QRScanner.playScanBeep();
          this.verifyToken(decodedText);
          const mRes = document.getElementById('modal-scanner-result');
          if (mRes) mRes.style.display = 'block';
        },
        () => {}
      ).catch(e => console.warn('Modal camera start err:', e));
    }
  },

  closeScannerModal() {
    const modal = document.getElementById('admin-quick-scanner-modal');
    if (modal) {
      modal.classList.remove('active');
    }
    if (this.modalQrScanner) {
      try {
        if (this.modalQrScanner.isScanning) {
          this.modalQrScanner.stop();
        }
      } catch (e) {}
      this.modalQrScanner = null;
    }
  }
};
