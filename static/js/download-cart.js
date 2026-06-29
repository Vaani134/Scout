/**
 * download-cart.js
 * ─────────────────
 * Client-side Download Cart for bulk product image collection.
 *
 * Storage  : localStorage key "scout_download_cart"
 * Each item: { id, name, sku, imageUrl, sourceDb, productUrl }
 *
 * Public API (window.DownloadCart):
 *   .add(item)           — add one item (deduped by id)
 *   .remove(id)          — remove by id
 *   .has(id)             — boolean
 *   .clear()             — empty the cart
 *   .items()             — returns array copy
 *   .count()             — number of items
 *   .openPanel()         — show side panel
 *   .closePanel()        — hide side panel
 *   .downloadSelected()  — ZIP selected items
 *   .downloadAll()       — ZIP everything in cart
 *   .onUpdate(fn)        — subscribe to cart changes
 */

(function () {
  "use strict";

  const STORAGE_KEY = "scout_download_cart";
  const MAX_ITEMS = 500;

  // ── Internal state ──────────────────────────────────────────────────────────
  let _cart = _load();
  let _listeners = [];

  // ── Persistence ─────────────────────────────────────────────────────────────
  function _load() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    } catch { return []; }
  }

  function _save() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(_cart)); }
    catch { /* quota exceeded — fail silently */ }
    _notify();
  }

  function _notify() {
    _listeners.forEach(fn => { try { fn(_cart.length); } catch { } });
    _renderBadge();       // updates FAB badge count
    // Only render panel items if the panel has been built (dc-list exists)
    if (document.getElementById("dc-list")) {
      _renderPanelItems();
    }
    _syncCheckboxes();    // syncs card checkboxes + button states
  }

  // ── Public API ───────────────────────────────────────────────────────────────
  const API = {

    add(item) {
      if (!item || !item.id) {
        console.warn("[DownloadCart] add() called with missing id:", item);
        return false;
      }
      if (_cart.some(c => c.id === item.id)) {
        // Already in cart — treat checkbox toggle as remove
        return "exists";
      }
      if (!item.imageUrl || item.imageUrl.trim() === "") {
        _toast("This product has no image to download.", "warning");
        console.warn("[DownloadCart] add() skipped — no imageUrl for:", item.name);
        return false;
      }
      if (_cart.length >= MAX_ITEMS) {
        _toast(`Cart is full (max ${MAX_ITEMS} items).`, "warning");
        return false;
      }
      _cart.push({
        id: String(item.id),
        name: item.name || "Unknown Product",
        sku: item.sku || "",
        imageUrl: item.imageUrl.trim(),
        sourceDb: item.sourceDb || "",
        productUrl: item.productUrl || "",
      });
      _save();
      _toast(`Added: ${item.name || "product"}`, "success");
      return true;
    },

    remove(id) {
      const before = _cart.length;
      _cart = _cart.filter(c => c.id !== String(id));
      if (_cart.length !== before) _save();
    },

    has(id) {
      return _cart.some(c => c.id === String(id));
    },

    clear() {
      _cart = [];
      _save();
      _selectedIds.clear();
      _renderPanelItems();
    },

    items() { return [..._cart]; },

    count() { return _cart.length; },

    onUpdate(fn) { _listeners.push(fn); },

    openPanel() { _openPanel(); },
    closePanel() { _closePanel(); },

    downloadSelected() {
      const ids = [..._selectedIds];
      if (!ids.length) {
        _toast("Select at least one item first.", "warning");
        return;
      }
      const items = _cart.filter(c => ids.includes(c.id));
      _downloadImages(items);
    },

    downloadAll() {
      if (!_cart.length) {
        _toast("Your cart is empty.", "warning");
        return;
      }
      _downloadImages([..._cart]);
    },

    downloadSingle(id) {
      const item = _cart.find(c => c.id === String(id));
      if (item) _downloadImages([item]);
    },

    /** Called by product cards / modals to add from raw product data */
    addFromProduct(p) {
      const imageUrl = (p.image_url || p.imageUrl || p.main_image || p.image || "").trim();
      if (!imageUrl) {
        _toast("This product has no image to download.", "warning");
        return false;
      }
      const id = String(p.source_db_id || "") + "_" + String(p.source_product_id || p.id || "");
      return API.add({
        id,
        name: p.name || "",
        sku: p.sku || "",
        imageUrl,
        sourceDb: p.database_name || (p.source_db_id ? "DB " + p.source_db_id : ""),
        productUrl: p.productUrl || "",
      });
    },
  };

  // ── Selection state ──────────────────────────────────────────────────────────
  const _selectedIds = new Set();

  // ── Badge ────────────────────────────────────────────────────────────────────
  function _renderBadge() {
    const badge = document.getElementById("dc-badge");
    const count = _cart.length;
    if (badge) {
      badge.textContent = count;
      badge.style.display = count > 0 ? "" : "none";
    }
    // update card checkboxes visual state
    _syncCheckboxes();
  }

  function _syncCheckboxes() {
    // Sync card checkboxes
    document.querySelectorAll(".dc-checkbox").forEach(cb => {
      const id = cb.dataset.cartId;
      if (id) cb.checked = API.has(id);
    });
    // Sync "Add to Cart" buttons
    document.querySelectorAll(".btn-add-to-cart[data-cart-id]").forEach(btn => {
      const id = btn.dataset.cartId;
      const inCart = id ? API.has(id) : false;
      btn.classList.toggle("btn-in-cart", inCart);
      // Only rewrite innerHTML if it doesn't have a live event attached
      // (the modal button is managed separately — skip it by checking for dc-cart-id)
      if (btn.id !== "pmodal-add-to-cart") {
        btn.innerHTML = inCart
          ? `<i class="bi bi-cart-check-fill me-1"></i>In Cart`
          : `<i class="bi bi-cart-plus me-1"></i>Add to Cart`;
      }
    });
  }

  // ── Toast notification ───────────────────────────────────────────────────────
  function _toast(msg, type = "info") {
    const container = _getOrCreateToastContainer();
    const el = document.createElement("div");
    const colorMap = { success: "#16a34a", warning: "#d97706", error: "#dc2626", info: "#2563eb" };
    el.style.cssText = `
      background:#fff; color:#111827; border-left:4px solid ${colorMap[type] || colorMap.info};
      border-radius:0.75rem; padding:0.75rem 1rem; box-shadow:0 8px 32px rgba(0,0,0,.12);
      font-size:0.88rem; max-width:320px; animation:dc-slide-in 0.2s ease;
      display:flex; align-items:center; gap:0.5rem;
    `;
    el.innerHTML = `<i class="bi bi-${type === "success" ? "check-circle-fill" : type === "warning" ? "exclamation-triangle-fill" : "info-circle-fill"}" style="flex-shrink:0;color:${colorMap[type]}"></i><span>${_esc(msg)}</span>`;
    container.appendChild(el);
    setTimeout(() => el.remove(), 3200);
  }

  function _getOrCreateToastContainer() {
    let c = document.getElementById("dc-toast-container");
    if (!c) {
      c = document.createElement("div");
      c.id = "dc-toast-container";
      document.body.appendChild(c);
    }
    return c;
  }

  // ── Panel HTML ───────────────────────────────────────────────────────────────
  function _buildPanel() {
    if (document.getElementById("dc-panel")) return;

    // Inject CSS keyframe for toast animation once
    if (!document.getElementById("dc-anim-style")) {
      const s = document.createElement("style");
      s.id = "dc-anim-style";
      s.textContent = `@keyframes dc-slide-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}`;
      document.head.appendChild(s);
    }

    const panel = document.createElement("div");
    panel.id = "dc-panel";
    panel.setAttribute("aria-label", "Download Cart");
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-modal", "true");
    panel.innerHTML = `
      <div id="dc-backdrop"></div>
      <aside id="dc-sheet">
        <!-- Header -->
        <div id="dc-header">
          <div>
            <p class="dc-eyebrow">Image Collection</p>
            <h2 id="dc-title">Download Cart</h2>
            <p id="dc-subtitle" class="dc-subtitle">0 items</p>
          </div>
          <button type="button" id="dc-close-btn" aria-label="Close Download Cart">
            <i class="bi bi-x-lg"></i>
          </button>
        </div>

        <!-- Toolbar -->
        <div id="dc-toolbar">
          <div id="dc-toolbar-left">
            <label class="dc-toolbar-check" title="Select all">
              <input type="checkbox" id="dc-select-all" />
              <span>All</span>
            </label>
            <button type="button" class="dc-btn-ghost dc-btn-sm" id="dc-remove-selected"
                    title="Remove selected from cart">
              <i class="bi bi-trash3"></i> Remove
            </button>
          </div>
          <div id="dc-toolbar-right">
            <button type="button" class="dc-btn dc-btn-sm dc-btn-secondary" id="dc-clear-btn">
              <i class="bi bi-x-circle me-1"></i>Clear all
            </button>
          </div>
        </div>

        <!-- Item list -->
        <div id="dc-list-wrapper">
          <ul id="dc-list" role="list"></ul>
          <div id="dc-empty-state">
            <i class="bi bi-cart3"></i>
            <p>Your cart is empty.</p>
            <p class="dc-empty-hint">Check the box on any product image to add it here.</p>
          </div>
        </div>

        <!-- Footer actions -->
        <div id="dc-footer">
          <button type="button" class="dc-btn dc-btn-secondary" id="dc-download-selected">
            <i class="bi bi-download me-1"></i>
            Download Selected (<span id="dc-sel-count">0</span>)
          </button>
          <button type="button" class="dc-btn dc-btn-primary" id="dc-download-all">
            <i class="bi bi-file-earmark-zip me-1"></i>
            Download All as ZIP
          </button>
        </div>
      </aside>
    `;
    document.body.appendChild(panel);

    // Wire events
    document.getElementById("dc-backdrop").addEventListener("click", _closePanel);
    document.getElementById("dc-close-btn").addEventListener("click", _closePanel);
    document.getElementById("dc-clear-btn").addEventListener("click", () => {
      if (_cart.length && confirm(`Clear all ${_cart.length} items from your cart?`)) {
        API.clear();
      }
    });
    document.getElementById("dc-remove-selected").addEventListener("click", () => {
      if (!_selectedIds.size) { _toast("Nothing selected.", "warning"); return; }
      _selectedIds.forEach(id => API.remove(id));
      _selectedIds.clear();
      _renderPanelItems();
    });
    document.getElementById("dc-select-all").addEventListener("change", e => {
      const checked = e.target.checked;
      _cart.forEach(c => checked ? _selectedIds.add(c.id) : _selectedIds.delete(c.id));
      _renderPanelItems();
    });
    document.getElementById("dc-download-selected").addEventListener("click", () => API.downloadSelected());
    document.getElementById("dc-download-all").addEventListener("click", () => API.downloadAll());

    document.addEventListener("keydown", e => {
      if (e.key === "Escape" && document.getElementById("dc-panel")?.classList.contains("open")) {
        _closePanel();
      }
    });
  }

  function _openPanel() {
    _buildPanel();
    // Force a fresh render every time the panel is opened
    // so items added since last open are always visible
    _renderPanelItems();
    const panel = document.getElementById("dc-panel");
    panel.classList.add("open");
    document.body.classList.add("dc-no-scroll");
  }

  function _closePanel() {
    const p = document.getElementById("dc-panel");
    if (p) p.classList.remove("open");
    document.body.classList.remove("dc-no-scroll");
  }

  // ── Render panel items ────────────────────────────────────────────────────────
  function _renderPanelItems() {
    const list = document.getElementById("dc-list");
    const empty = document.getElementById("dc-empty-state");
    const subtitle = document.getElementById("dc-subtitle");
    const selCount = document.getElementById("dc-sel-count");
    const selAllCb = document.getElementById("dc-select-all");
    if (!list) return;

    const count = _cart.length;
    if (subtitle) subtitle.textContent = `${count} item${count !== 1 ? "s" : ""}`;
    if (selCount) selCount.textContent = _selectedIds.size;

    if (!count) {
      list.innerHTML = "";
      if (empty) empty.style.display = "";
      if (selAllCb) { selAllCb.checked = false; selAllCb.indeterminate = false; }
      return;
    }
    if (empty) empty.style.display = "none";

    // Select-all checkbox state
    if (selAllCb) {
      if (_selectedIds.size === 0) { selAllCb.checked = false; selAllCb.indeterminate = false; }
      else if (_selectedIds.size === count) { selAllCb.checked = true; selAllCb.indeterminate = false; }
      else { selAllCb.checked = false; selAllCb.indeterminate = true; }
    }

    list.innerHTML = _cart.map(item => {
      const selected = _selectedIds.has(item.id);
      const dbLabel = item.sourceDb ? `<span class="dc-item-db">${_esc(item.sourceDb)}</span>` : "";
      const skuLabel = item.sku ? `<span class="dc-item-sku">SKU: ${_esc(item.sku)}</span>` : "";
      return `
        <li class="dc-item ${selected ? "dc-item-selected" : ""}" data-id="${_esc(item.id)}">
          <label class="dc-item-check">
            <input type="checkbox" class="dc-item-cb" data-id="${_esc(item.id)}"
                   ${selected ? "checked" : ""} />
          </label>
          <div class="dc-item-thumb-wrap">
            <img class="dc-item-thumb" src="${_esc(item.imageUrl)}" alt="${_esc(item.name)}"
                 onerror="this.style.display='none';this.nextElementSibling.style.display='flex';" />
            <div class="dc-item-thumb-ph" style="display:none;"><i class="bi bi-image"></i></div>
          </div>
          <div class="dc-item-info">
            <p class="dc-item-name">${_esc(item.name)}</p>
            <div class="dc-item-meta">${skuLabel}${dbLabel}</div>
          </div>
          <div class="dc-item-actions">
            <button type="button" class="dc-action-btn dc-dl-single" data-id="${_esc(item.id)}"
                    title="Download this image">
              <i class="bi bi-download"></i>
            </button>
            <button type="button" class="dc-action-btn dc-remove-btn" data-id="${_esc(item.id)}"
                    title="Remove from cart">
              <i class="bi bi-x-lg"></i>
            </button>
          </div>
        </li>
      `;
    }).join("");

    // Re-attach item events
    list.querySelectorAll(".dc-item-cb").forEach(cb => {
      cb.addEventListener("change", e => {
        const id = e.target.dataset.id;
        e.target.checked ? _selectedIds.add(id) : _selectedIds.delete(id);
        _renderPanelItems();
      });
    });
    list.querySelectorAll(".dc-remove-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.id;
        _selectedIds.delete(id);
        API.remove(id);
      });
    });
    list.querySelectorAll(".dc-dl-single").forEach(btn => {
      btn.addEventListener("click", () => API.downloadSingle(btn.dataset.id));
    });
  }

  // ── ZIP / image download ──────────────────────────────────────────────────────
  async function _downloadImages(items) {
    if (!items.length) return;

    // Single image — direct download without ZIP
    if (items.length === 1) {
      _downloadSingleImage(items[0]);
      return;
    }

    // Multiple images — build ZIP using JSZip
    if (typeof JSZip === "undefined") {
      _toast("JSZip library not loaded. Cannot create ZIP.", "error");
      return;
    }

    _setDownloadProgress(true, "Preparing download…");

    const zip = new JSZip();
    const imgFolder = zip;   // flat structure: all images in root
    const usedNames = new Set();
    let done = 0;

    const results = await Promise.allSettled(
      items.map(item => _fetchImageAsBlob(item, imgFolder, usedNames)
        .then(() => {
          done++;
          _setDownloadProgress(true, `Fetching images… ${done}/${items.length}`);
        })
      )
    );

    const failed = results.filter(r => r.status === "rejected").length;
    if (failed) _toast(`${failed} image(s) could not be fetched and were skipped.`, "warning");

    if (done === 0) {
      _setDownloadProgress(false);
      _toast("No images could be downloaded.", "error");
      return;
    }

    _setDownloadProgress(true, "Building ZIP…");
    try {
      const blob = await zip.generateAsync({ type: "blob", compression: "STORE" });
      _triggerDownload(blob, "Downloads.zip");
      _toast(`ZIP downloaded with ${done} image(s).`, "success");
      
      // Log download to backend
      _logDownload(items, 'zip');
    } catch (err) {
      _toast("Failed to build ZIP: " + err.message, "error");
    } finally {
      _setDownloadProgress(false);
    }
  }

  async function _fetchImageAsBlob(item, zip, usedNames) {
    // Route through server-side proxy to bypass CORS on remote image hosts.
    // Falls back to a direct fetch if the proxy itself fails (e.g. dev mode
    // where the image is served from the same origin).
    const proxyUrl = `/api/image-proxy?url=${encodeURIComponent(item.imageUrl)}`;

    let resp;
    try {
      resp = await fetch(proxyUrl);
    } catch (err) {
      throw new Error(`Proxy fetch failed: ${err.message}`);
    }

    if (!resp.ok) {
      let reason = `HTTP ${resp.status}`;
      try { const j = await resp.json(); reason = j.error || reason; } catch { }
      throw new Error(reason);
    }

    const blob = await resp.blob();
    const filename = _safeFilename(item, blob.type, usedNames);
    usedNames.add(filename);
    zip.file(filename, blob);
  }

  function _downloadSingleImage(item) {
    // Use the proxy URL so the browser's <a download> works cross-origin.
    const proxyUrl = `/api/image-proxy?url=${encodeURIComponent(item.imageUrl)}`;
    const link = document.createElement("a");
    link.href = proxyUrl;
    link.download = _safeFilename(item, "", new Set());
    document.body.appendChild(link);
    link.click();
    link.remove();
    _toast(`Downloading: ${item.name}`, "success");
    
    // Log download to backend
    _logDownload([item], 'single');
  }

  function _safeFilename(item, mimeType, usedNames) {
    // Try to keep original filename from URL
    let base = "";
    try {
      const url = new URL(item.imageUrl, window.location.href);
      const parts = url.pathname.split("/");
      base = parts[parts.length - 1] || "";
    } catch { }

    if (!base) {
      // Fall back to product name + SKU
      const namePart = (item.name || "product").replace(/[^a-zA-Z0-9_\-\s]/g, "").trim().replace(/\s+/g, "_").slice(0, 40);
      const skuPart = item.sku ? "_" + item.sku.replace(/[^a-zA-Z0-9]/g, "") : "";
      const ext = _mimeToExt(mimeType);
      base = `${namePart}${skuPart}${ext}`;
    }

    // Ensure unique within the ZIP
    if (!usedNames.has(base)) return base;
    const dotIdx = base.lastIndexOf(".");
    const stem = dotIdx > -1 ? base.slice(0, dotIdx) : base;
    const ext = dotIdx > -1 ? base.slice(dotIdx) : "";
    let i = 1;
    while (usedNames.has(`${stem}_${i}${ext}`)) i++;
    return `${stem}_${i}${ext}`;
  }

  function _mimeToExt(mime) {
    const m = { "image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif" };
    return m[mime] || ".jpg";
  }

  function _triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
  }

  // ── Download logging ───────────────────────────────────────────────────────────
  async function _logDownload(items, downloadType) {
    try {
      const productIds = items.map(i => i.id);
      const productNames = items.map(i => i.name);
      const sourceDb = items[0]?.sourceDb || '';
      
      await fetch('/api/auth/log-download', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          product_ids: productIds,
          product_names: productNames,
          source_db: sourceDb,
          download_type: downloadType,
          number_of_products: items.length
        })
      });
    } catch (err) {
      // Silently fail - don't block the download if logging fails
      console.warn('[DownloadCart] Failed to log download:', err);
    }
  }

  // ── Progress overlay ─────────────────────────────────────────────────────────
  function _setDownloadProgress(show, msg) {
    let overlay = document.getElementById("dc-progress-overlay");
    if (!overlay) {
      overlay = document.createElement("div");
      overlay.id = "dc-progress-overlay";
      overlay.innerHTML = `
        <div id="dc-progress-card">
          <div class="spinner-border text-primary" role="status" style="width:2rem;height:2rem;"></div>
          <p id="dc-progress-msg" class="mb-0 mt-2 text-muted" style="font-size:.9rem;"></p>
        </div>`;
      document.body.appendChild(overlay);
    }
    const msgEl = document.getElementById("dc-progress-msg");
    if (msgEl) msgEl.textContent = msg || "";
    overlay.style.display = show ? "flex" : "none";
  }

  // ── Floating button ──────────────────────────────────────────────────────────
  function _buildFAB() {
    if (document.getElementById("dc-fab")) return;
    const fab = document.createElement("button");
    fab.id = "dc-fab";
    fab.type = "button";
    fab.setAttribute("aria-label", "Open Download Cart");
    fab.title = "Download Cart";
    fab.innerHTML = `
      <i class="bi bi-cart3" id="dc-fab-icon"></i>
      <span id="dc-badge" style="display:none;">0</span>
    `;
    fab.addEventListener("click", _openPanel);
    document.body.appendChild(fab);
  }

  // ── Utility ──────────────────────────────────────────────────────────────────
  function _esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  // ── Init ─────────────────────────────────────────────────────────────────────
  function _init() {
    _buildFAB();
    _renderBadge();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", _init);
  } else {
    _init();
  }

  // Expose to global scope
  window.DownloadCart = API;

})();
