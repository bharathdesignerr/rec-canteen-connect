/**
 * REC Canteen Connect - Camera QR Scanner & Queue Token Verification
 * Rajalakshmi Engineering College (REC), Chennai
 * 
 * Capabilities:
 * - Powered by local offline-ready Html5Qrcode engine with zero external dependencies
 * - Camera device detection, enumeration & dropdown selector (Webcam / Back Camera / Front Camera)
 * - Mobile rear camera preference (facingMode: "environment")
 * - Smart QR Type Identification:
 *     * Detects UPI Payment QRs (upi://pay...) and guides user to scan Order QR
 *     * Automatically extracts Order Pass tokens and queries database
 * - Instant frame decoding with debouncing and processing lock (prevents duplicate scans)
 * - Web Audio API audio beep feedback on successful scan
 * - Centered viewport HUD with animated laser scanline and glowing corner brackets
 * - Single Start/Stop Camera toggle button (no duplicate buttons)
 * - Hardware camera release on scanner stop and page navigation
 * - Manual token / order ID lookup fallback with instant Enter-key support
 * - "Scan Next Order" instant re-arming without full page reload
 */

const QRScanner = {
  html5QrCode: null,
  cameras: [],
  selectedCameraId: null,
  isScanning: false,
  isProcessing: false,
  scanCooldown: false,
  lastScannedText: null,
  lastScanTime: 0,
  currentFacingMode: 'environment',

  async init() {
    // Setup manual input Enter-key listener
    const manualInput = document.getElementById('manual-token-input');
    if (manualInput) {
      manualInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          this.handleManualSubmit();
        }
      });
    }

    // Stop camera if user closes or navigates away
    window.addEventListener('beforeunload', () => {
      this.stopCamera(false);
    });
    window.addEventListener('pagehide', () => {
      this.stopCamera(false);
    });

    // Enumerate available camera devices
    await this.enumerateCameras();
  },

  async enumerateCameras() {
    const selectEl = document.getElementById('camera-select');
    if (!selectEl) return;

    if (typeof Html5Qrcode === 'undefined') {
      console.warn('Html5Qrcode library not loaded yet; fallback ready.');
      return;
    }

    try {
      this.cameras = await Html5Qrcode.getCameras();
      selectEl.innerHTML = '';

      if (this.cameras && this.cameras.length > 0) {
        // Find best default: prefer rear/back camera on mobile
        let defaultIndex = 0;
        this.cameras.forEach((cam, idx) => {
          const opt = document.createElement('option');
          opt.value = cam.id;
          opt.textContent = cam.label || `Camera ${idx + 1}`;
          const lbl = (cam.label || '').toLowerCase();
          if (lbl.includes('back') || lbl.includes('rear') || lbl.includes('environment')) {
            defaultIndex = idx;
          }
          selectEl.appendChild(opt);
        });

        selectEl.selectedIndex = defaultIndex;
        this.selectedCameraId = this.cameras[defaultIndex].id;

        // Show camera flip button if more than 1 camera exists
        const flipBtn = document.getElementById('btn-switch-camera');
        if (flipBtn && this.cameras.length > 1) {
          flipBtn.style.display = 'inline-flex';
        }
      } else {
        const opt = document.createElement('option');
        opt.value = '';
        opt.textContent = 'Standard Camera (Auto)';
        selectEl.appendChild(opt);
      }
    } catch (err) {
      console.warn('Camera enumeration error (permission might be requested on start):', err);
      selectEl.innerHTML = '<option value="">Auto-Detect Camera</option>';
    }
  },

  async onCameraSelected(cameraId) {
    this.selectedCameraId = cameraId;
    if (this.isScanning) {
      await this.stopCamera(false);
      await this.startCamera();
    }
  },

  async startCamera(containerId = 'qr-reader') {
    if (this.isScanning) return;

    this.updateStatus('requesting', 'Requesting camera access...');
    const placeholder = document.getElementById('scanner-placeholder');
    const laser = document.getElementById('scanner-laser');
    const toggleBtn = document.getElementById('btn-toggle-camera');

    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('Camera access is not supported by this browser. Please use HTTPS or localhost.');
      }

      if (typeof Html5Qrcode === 'undefined') {
        throw new Error('QR Scanning engine is initializing. Please wait a moment or use manual token entry.');
      }

      // Clean up any existing instance
      if (this.html5QrCode) {
        try {
          if (this.html5QrCode.isScanning) {
            await this.html5QrCode.stop();
          }
        } catch (e) {
          // ignore
        }
        this.html5QrCode = null;
      }

      // Ensure reader container exists
      let readerEl = document.getElementById(containerId);
      if (!readerEl) {
        const viewport = document.getElementById('scanner-viewport');
        if (viewport) {
          readerEl = document.createElement('div');
          readerEl.id = containerId;
          readerEl.style.width = '100%';
          readerEl.style.height = '100%';
          viewport.insertBefore(readerEl, viewport.firstChild);
        }
      }

      this.html5QrCode = new Html5Qrcode(containerId);

      const cameraConfig = this.selectedCameraId 
        ? { deviceId: { exact: this.selectedCameraId } }
        : { facingMode: this.currentFacingMode };

      const qrConfig = {
        fps: 15,
        qrbox: { width: 250, height: 250 },
        aspectRatio: 1.0,
        disableFlip: false
      };

      await this.html5QrCode.start(
        cameraConfig,
        qrConfig,
        (decodedText, decodedResult) => {
          this.onSuccessfulScan(decodedText);
        },
        (errorMessage) => {
          // Frame parsed without QR - continuous scanning
        }
      );

      this.isScanning = true;
      this.isProcessing = false;
      this.scanCooldown = false;

      // Update UI elements
      if (placeholder) placeholder.style.display = 'none';
      if (laser) laser.style.display = 'block';

      if (toggleBtn) {
        toggleBtn.textContent = '⏹ Stop Camera';
        toggleBtn.className = 'btn btn-secondary btn-sm';
      }

      this.updateStatus('active', 'Camera Active • Align Student QR Code Within Frame');
      if (typeof showToast === 'function') {
        showToast('Camera online. Align student QR pass inside frame.', 'info');
      }

      // Re-enumerate cameras if labels were blank before permission
      if (this.cameras.length === 0 || !this.cameras[0].label) {
        this.enumerateCameras();
      }

    } catch (err) {
      console.warn('Camera start error:', err);
      this.isScanning = false;
      this.updateStatus('error', 'Camera Unavailable • Use Manual Token Lookup Below');

      let errorMsg = 'Could not access device camera.';
      if (err.name === 'NotAllowedError' || err.message?.includes('Permission denied')) {
        errorMsg = 'Camera permission was denied. Please allow camera access in your browser settings (click the lock/camera icon in your address bar).';
      } else if (err.name === 'NotFoundError' || err.message?.includes('not found')) {
        errorMsg = 'No video camera detected on this terminal. You can verify orders using the manual token entry below.';
      } else if (window.location.protocol !== 'https:' && window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1') {
        errorMsg = 'Browsers require HTTPS for camera streaming. Access via https:// or localhost.';
      } else if (err.message) {
        errorMsg = err.message;
      }

      if (placeholder) {
        placeholder.style.display = 'flex';
        placeholder.innerHTML = `
          <div class="scanner-placeholder-icon">⚠️</div>
          <div class="scanner-placeholder-title">Camera Access Required</div>
          <p class="scanner-placeholder-text">${errorMsg}</p>
          <button type="button" onclick="QRScanner.focusManualInput()" class="btn btn-gold btn-sm" style="margin-top:10px;">
            Enter Queue Token Manually &darr;
          </button>
        `;
      }

      if (typeof showToast === 'function') {
        showToast('Camera unavailable. You can enter token numbers manually below.', 'warning');
      }
      this.focusManualInput();
    }
  },

  async stopCamera(updateUi = true) {
    if (this.html5QrCode) {
      try {
        if (this.html5QrCode.isScanning) {
          await this.html5QrCode.stop();
        }
      } catch (e) {
        console.warn('Error stopping html5QrCode:', e);
      }
      this.html5QrCode = null;
    }

    this.isScanning = false;
    this.isProcessing = false;

    if (updateUi) {
      const placeholder = document.getElementById('scanner-placeholder');
      if (placeholder) {
        placeholder.style.display = 'flex';
        placeholder.innerHTML = `
          <div class="scanner-placeholder-icon">📷</div>
          <div class="scanner-placeholder-title">Camera Inactive</div>
          <p class="scanner-placeholder-text">Click "Start Camera" to scan live QR passes from students' mobile screens.</p>
          <button type="button" onclick="QRScanner.startCamera()" class="btn btn-primary btn-sm scanner-start-btn">
            ▶ Start Camera Scanner
          </button>
        `;
      }

      const laser = document.getElementById('scanner-laser');
      if (laser) laser.style.display = 'none';

      const toggleBtn = document.getElementById('btn-toggle-camera');
      if (toggleBtn) {
        toggleBtn.textContent = '📷 Start Camera';
        toggleBtn.className = 'btn btn-primary btn-sm';
      }

      this.updateStatus('standby', 'Camera Standby • Ready to Activate');
    }
  },

  toggleCamera() {
    if (this.isScanning) {
      this.stopCamera(true);
    } else {
      this.startCamera();
    }
  },

  async switchCamera() {
    if (this.cameras && this.cameras.length > 1) {
      const selectEl = document.getElementById('camera-select');
      let nextIndex = (selectEl.selectedIndex + 1) % this.cameras.length;
      selectEl.selectedIndex = nextIndex;
      this.selectedCameraId = this.cameras[nextIndex].id;
    } else {
      this.currentFacingMode = this.currentFacingMode === 'environment' ? 'user' : 'environment';
      this.selectedCameraId = null;
    }

    await this.stopCamera(false);
    await this.startCamera();
  },

  onSuccessfulScan(scannedPayload) {
    // Prevent duplicate scan events while processing
    if (this.isProcessing || this.scanCooldown) return;

    const trimmed = (scannedPayload || '').trim();
    if (!trimmed) return;

    // Check duplicate debounce (avoid re-scanning same QR within 3 seconds)
    const now = Date.now();
    if (this.lastScannedText === trimmed && now - this.lastScanTime < 3000) {
      return;
    }

    this.isProcessing = true;
    this.scanCooldown = true;
    this.lastScannedText = trimmed;
    this.lastScanTime = now;

    // 1. Check if this is a UPI Payment QR
    const lower = trimmed.toLowerCase();
    if (lower.startsWith('upi://') || lower.includes('upi://pay') || lower.startsWith('upi:')) {
      this.playWarningBeep();
      this.updateStatus('warning', '⚠️ Payment QR Detected • Not an Order Pass');
      
      const resultBox = document.getElementById('scanner-result-box');
      if (resultBox) {
        resultBox.style.display = 'block';
        resultBox.innerHTML = `
          <div class="card" style="background:#FFFBEB; border:2px solid #F59E0B; color:#92400E; padding:24px; border-radius:var(--radius-lg); text-align:center; box-shadow:0 8px 24px rgba(245, 158, 11, 0.15); animation:fadeIn 0.25s ease;">
            <div style="font-size:2.8rem; margin-bottom:8px;">💳</div>
            <h3 style="color:#B45309; font-weight:900; margin-bottom:8px; font-size:1.25rem;">This is a Payment QR</h3>
            <p style="font-size:0.95rem; line-height:1.5; max-width:520px; margin:0 auto 16px; color:#78350F;">
              <strong>This is a payment QR. Please scan the Order QR from the student's receipt.</strong>
            </p>
            <div style="background:#FEF3C7; padding:10px 14px; border-radius:8px; font-size:0.8rem; font-family:monospace; margin-bottom:18px; word-break:break-all; color:#92400E;">
              Detected: ${this.escapeHtml(trimmed.substring(0, 75))}...
            </div>
            <div style="display:flex; justify-content:center; gap:10px; flex-wrap:wrap;">
              <button type="button" onclick="QRScanner.scanNextOrder()" class="btn btn-primary btn-md" style="font-weight:700;">
                📷 Scan Student's Order QR Pass
              </button>
            </div>
          </div>
        `;
        resultBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }

      if (typeof showToast === 'function') {
        showToast("This is a payment QR. Please scan the Order QR from the student's receipt.", 'warning');
      }

      // Fast reset so counter staff can immediately scan the real Order QR pass
      setTimeout(() => {
        this.scanCooldown = false;
        this.isProcessing = false;
        if (this.isScanning) {
          this.updateStatus('active', 'Camera Active • Align Student Order QR Within Frame');
        }
      }, 2500);
      return;
    }

    // 2. Valid Order QR detected!
    this.playScanBeep();
    const viewport = document.getElementById('scanner-viewport');
    if (viewport) {
      viewport.classList.add('scanner-scan-success');
      setTimeout(() => viewport.classList.remove('scanner-scan-success'), 1200);
    }

    this.updateStatus('success', '✅ Valid Order QR Pass Captured! Retrieving records...');

    // Extract token number from payload if structured
    let token = trimmed;
    if (trimmed.includes('REC-TOKEN:')) {
      const match = trimmed.match(/REC-TOKEN:([A-Z0-9-]+)/);
      if (match && match[1]) token = match[1];
    } else if (trimmed.includes('ORD:')) {
      const match = trimmed.match(/ORD:([A-Z0-9-]+)/);
      if (match && match[1]) token = match[1];
    }

    const input = document.getElementById('manual-token-input');
    if (input) input.value = token;

    // Trigger Admin verification
    if (typeof AdminApp !== 'undefined' && AdminApp.verifyToken) {
      AdminApp.verifyToken(trimmed);
    }

    // Cooldown reset after 3 seconds so admin can scan next order
    setTimeout(() => {
      this.scanCooldown = false;
      this.isProcessing = false;
      if (this.isScanning) {
        this.updateStatus('active', 'Camera Active • Align Student QR Code Within Frame');
      }
    }, 3000);
  },

  scanNextOrder() {
    this.isProcessing = false;
    this.scanCooldown = false;
    this.lastScannedText = null;

    const input = document.getElementById('manual-token-input');
    if (input) {
      input.value = '';
    }

    // Clear previous result card
    const resultBox = document.getElementById('scanner-result-box');
    if (resultBox) {
      resultBox.style.display = 'none';
      resultBox.innerHTML = '';
    }

    // If camera is stopped, restart it
    if (!this.isScanning) {
      this.startCamera();
    } else {
      this.updateStatus('active', 'Camera Active • Align Next Student QR Pass');
    }

    // Scroll to viewport smoothly
    const viewport = document.getElementById('scanner-viewport');
    if (viewport) {
      viewport.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    if (typeof showToast === 'function') {
      showToast('Ready to scan next order!', 'info');
    }
  },

  handleManualSubmit() {
    const input = document.getElementById('manual-token-input');
    if (!input || !input.value.trim()) {
      if (typeof showToast === 'function') {
        showToast('Please enter a queue token or order number.', 'warning');
      }
      this.focusManualInput();
      return;
    }

    const token = input.value.trim();
    
    // Check if user manually pasted a UPI URI
    const lower = token.toLowerCase();
    if (lower.startsWith('upi://') || lower.includes('upi://pay') || lower.startsWith('upi:')) {
      this.playWarningBeep();
      if (typeof showToast === 'function') {
        showToast("This is a payment QR. Please scan the Order QR from the student's receipt.", 'warning');
      }
      return;
    }

    this.playScanBeep();
    this.updateStatus('requesting', `Verifying token: ${token.toUpperCase()}...`);
    if (typeof AdminApp !== 'undefined' && AdminApp.verifyToken) {
      AdminApp.verifyToken(token);
    }
  },

  triggerDemoScan(demoToken) {
    const input = document.getElementById('manual-token-input');
    if (input) input.value = demoToken;
    this.playScanBeep();
    this.updateStatus('requesting', `Verifying test token: ${demoToken}...`);
    if (typeof AdminApp !== 'undefined' && AdminApp.verifyToken) {
      AdminApp.verifyToken(demoToken);
    }
  },

  focusManualInput() {
    const input = document.getElementById('manual-token-input');
    if (input) {
      input.focus();
      input.select();
    }
  },

  playScanBeep() {
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.type = 'sine';
      osc.frequency.setValueAtTime(880, ctx.currentTime); // 880Hz (A5)
      gain.gain.setValueAtTime(0.25, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.15);
      osc.start();
      osc.stop(ctx.currentTime + 0.15);
    } catch (e) {}
  },

  playWarningBeep() {
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(440, ctx.currentTime);
      osc.frequency.setValueAtTime(330, ctx.currentTime + 0.1);
      gain.gain.setValueAtTime(0.3, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.25);
      osc.start();
      osc.stop(ctx.currentTime + 0.25);
    } catch (e) {}
  },

  updateStatus(state, message) {
    const bar = document.getElementById('scanner-status-bar');
    const text = document.getElementById('scanner-status-text');
    if (text) text.textContent = message;

    if (bar) {
      bar.className = 'scanner-status-bar status-' + state;
    }
  },

  escapeHtml(str) {
    return (str || '').replace(/[&<>"']/g, function(m) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m];
    });
  }
};

document.addEventListener('DOMContentLoaded', () => {
  QRScanner.init();
});
