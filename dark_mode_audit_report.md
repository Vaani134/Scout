# Dark Mode CSS Audit Report

This report presents a comprehensive audit of the application's CSS and HTML templates. It identifies hardcoded colors, components that do not adapt to dark mode, and specific selectors or classes that cause accessibility, contrast, or text visibility failures when the dark theme is active (`body.theme-dark`).

---

## 1. Global Stylesheet (`static/css/theme.css`)

| Selector / Element | Current Color Style | Why it Breaks Dark Mode | Recommended Fix / Variable |
| :--- | :--- | :--- | :--- |
| `.ac-type-product` | `background: #dbeafe;`<br>`color: #1d4ed8;` | Forces a bright light-blue background and dark-blue text inside autocomplete list, which is visually jarring in dark mode. | Use soft transparent/muted variables:<br>`background: rgba(37, 99, 235, 0.15);`<br>`color: var(--accent);` |
| `.ac-type-brand` | `background: #fef9c3;`<br>`color: #854d0e;` | Forces a bright light-yellow background and dark-yellow text. | Use soft warning variables:<br>`background: rgba(217, 119, 6, 0.15);`<br>`color: var(--warning);` |
| `.ac-type-category` | `background: #dcfce7;`<br>`color: #166534;` | Forces a bright light-green background and dark-green text. | Use soft success variables:<br>`background: rgba(22, 163, 74, 0.15);`<br>`color: var(--success);` |
| `.badge-high` | `background: #dcfce7;`<br>`color: #166534;` | Forces a bright green badge. Clashes with dark mode background. | Use soft success variables:<br>`background: rgba(22, 163, 74, 0.15);`<br>`color: var(--success);` |
| `.badge-medium` | `background: #dbeafe;`<br>`color: #1d4ed8;` | Forces a bright blue badge. | Use soft accent variables:<br>`background: rgba(37, 99, 235, 0.15);`<br>`color: var(--accent);` |
| `.badge-low` | `background: #fef3c7;`<br>`color: #92400e;` | Forces a bright yellow badge. | Use soft warning variables:<br>`background: rgba(217, 119, 6, 0.15);`<br>`color: var(--warning);` |
| `#dc-badge` | `border: 2px solid #fff;` | White border creates a harsh ring on the red badge against dark backgrounds. | Set border to match the theme background:<br>`border: 2px solid var(--surface);` |
| `.dc-remove-btn:hover` | `background: #fee2e2;`<br>`color: #dc2626;` | Forces a bright light-red background on hover in dark mode. | Use soft danger variables:<br>`background: rgba(220, 38, 38, 0.15);`<br>`color: var(--danger);` |
| `.dc-checkbox` | `border: 2px solid rgba(255,255,255,0.85);`<br>`background: rgba(255,255,255,0.9);` | Forces a solid white background and border on custom cart checkboxes. | Use theme-aware borders and backgrounds:<br>`border: 2px solid var(--border);`<br>`background: var(--surface-soft);` |

---

## 2. Template: Search & Results (`templates/index.html`)

| Selector / Element Location | Current Class / Inline Style | Why it Breaks Dark Mode | Recommended Fix / Variable |
| :--- | :--- | :--- | :--- |
| Line 365: Product title link | `class="... text-dark ..."` | Forces the title text to remain dark/black. It is completely invisible on dark cards. | Remove the `text-dark` class so that the link inherits the CSS variable `var(--text)`. |
| Line 381: Category badge | `class="badge bg-light text-dark border"` | Keeps the category badge bright white/gray with dark text. | Use a theme-compatible soft styling class or `var(--surface-soft)` & `var(--text)`. |
| Line 725, 727: Group & Inactive badges | `bg-info text-dark`<br>`bg-warning text-dark` | Forces bright utility badges. | Use theme-aware colors or custom soft variables. |
| Line 781: Table headers in JS modal builder | `class="w-35 bg-light"` | Renders a light-gray table header row background inside the details modal. | Replace `bg-light` with a style that targets `var(--surface-soft)`. |
| Line 1030, 1040, 1069, 1081, 1093: JS `setStatus` color overrides | Dynamic hex strings:<br>`#dc2626`, `#6b7280`, `#d97706`, `#16a34a` | Overrides styling directly in inline CSS. The gray `#6b7280` is too dark to read on dark backgrounds. | Pass CSS variables instead of hardcoded colors:<br>`var(--danger)`, `var(--muted)`, `var(--warning)`, `var(--success)`. |

---

## 3. Template: Autocomplete Badge (`templates/base.html`)

| Selector / Element Location | Current Style | Why it Breaks Dark Mode | Recommended Fix / Variable |
| :--- | :--- | :--- | :--- |
| Line 170: Fuzzy Suggestion badge | `style="background:#fce7f3;color:#9d174d;..."` | Forces light pink background and dark pink text, standing out too harshly in dark mode. | Use a custom class `.ac-type-fuzzy` with dynamic variables:<br>`background: rgba(236, 72, 153, 0.15);`<br>`color: var(--accent);` (or a soft pink variable). |

---

## 4. Template: Product Details Page (`templates/product.html`)

| Selector / Element Location | Current Style / Class | Why it Breaks Dark Mode | Recommended Fix / Variable |
| :--- | :--- | :--- | :--- |
| Line 25: Product image background | `style="... background:#f8fafc; ..."` | Creates a bright white background square behind the product image. | Replace `#f8fafc` with `var(--surface-soft)`. |
| Line 29, 33: Placeholder container background | `style="... background:#f1f5f9; ... color:#cbd5e1;"` | Creates a bright light-gray box for missing images, and the icon color is too light. | Replace with theme variables:<br>`background: var(--surface-soft);`<br>`color: var(--muted);` |
| Line 63, 69: Badges | `bg-info text-dark`<br>`bg-warning text-dark` | Same as `index.html` badges; stays bright light-color. | Replace with custom theme badges or soft theme classes. |
| Lines 96-144: Key details table headers | `class="bg-light"` | Table `<th>` elements retain a light background which clashes with the dark card. | Remove `bg-light` or replace with a theme-aware variable style (`var(--surface-soft)`). |

---

## 5. Template: Dashboard (`templates/dashboard.html`)

| Selector / Element Location | Current Style / Class | Why it Breaks Dark Mode | Recommended Fix / Variable |
| :--- | :--- | :--- | :--- |
| Line 22: `.stat-label` in page CSS | `color: #64748b;` | Hardcoded dark gray text. Has extremely low contrast in dark mode. | Use `color: var(--muted);`. |
| Line 27: `.bar-track` (Category/Brand progress) | `background: #e2e8f0;` | Hardcoded light gray track. Renders as a bright line in dark mode. | Use `background: var(--border);` or `var(--surface-strong);`. |
| Line 29: `.bar-count` (Category/Brand counts) | `color: #64748b;` | Hardcoded dark gray text. Low contrast. | Use `color: var(--muted);`. |
| Line 209: Last index time stat card | `class="stat-value text-dark"` | Forces the stat value text to be black, making it completely invisible on a dark background. | Remove the `text-dark` class to let it inherit the default text color or use `text-primary`. |
| Line 220: Stat card icon style | `class="stat-icon bg-dark bg-opacity-10 text-dark"` | Forces a dark background and dark icon color, making it invisible. | Use variable/theme class or accent color, e.g. `bg-secondary bg-opacity-10 text-secondary`. |
| Lines 530, 593, 661 & Line 474: Chart.js configurations | `grid: { color: "#f1f5f9" }`<br>`Chart.defaults.color = "#64748b"` | Renders bright light-gray grid lines and dark gray labels on a dark canvas, breaking readability. | Dynamically set colors depending on the active theme by reading CSS variables using JavaScript. |

---

## 6. Template: Data Sync Page (`templates/sync.html`)

| Selector / Element Location | Current Style / Class | Why it Breaks Dark Mode | Recommended Fix / Variable |
| :--- | :--- | :--- | :--- |
| Lines 12-17: `.status-*` badges | Hardcoded light backgrounds (`#f1f5f9`, `#dbeafe`, etc.) and dark text. | Badges remain extremely bright and do not adapt to dark mode. | Use soft/semi-transparent variants:<br>`background: rgba(var(--badge-color-rgb), 0.15);`<br>`color: var(--badge-color);` |
| Line 20: `.sync-progress` track | `background:#e2e8f0;` | Progress bar track is hardcoded to a light gray. | Use `background: var(--border);` or `var(--surface-strong);`. |
| Line 29: `.sync-progress-fill.skipped` | `background: #cbd5e1;` | Hardcoded light gray. | Use `background: var(--muted);`. |
| Lines 33-37: `.sync-row.row-*` | Hardcoded light backgrounds (`#eff6ff`, `#f0fdf4`, etc.) | When a row is active (e.g. running), it turns bright white/blue, making the text unreadable (white text on white). | Add dark mode overrides using soft semi-transparent colors:<br>`body.theme-dark .sync-row.row-running { background: rgba(37, 99, 235, 0.15); }` |
| Lines 60-61: `.sync-stat-strip` | `background:#f8fafc;`<br>`border:1px solid #e2e8f0;` | Stat bar retains a bright white background and light border. | Use theme variables:<br>`background: var(--surface-soft);`<br>`border: 1px solid var(--border);` |
| Lines 82-83: `.history-ok` & `.history-error` | `color: #166534;`<br>`color: #991b1b;` | Hardcoded dark text colors. Completely unreadable in dark mode. | Use theme-aware colors:<br>`color: var(--success);`<br>`color: var(--danger);` |
| Line 166: Select container inline style | `style="background:#f1f5f9; ..."` | Dropdown selector background remains bright white. | Replace with `var(--surface-soft)`. |
| Line 262: Console section header icon | `class="bi bi-terminal text-dark me-2"` | Icon is dark/black and invisible. | Remove `text-dark` or replace with `text-muted`. |
| Lines 870, 878, 883, 896, 918: JS dynamic background updates | Dynamic inline styles setting background to `#fef9c3`, `#f0fdf4`, `#fef2f2`, `#eff6ff` | Overrides themes dynamically. Creates unreadable rows/strips. | Assign CSS classes instead of inline backgrounds, or check `document.body.classList.contains('theme-dark')` to use dark-compatible colors. |

---

## 7. Template: Connection Settings (`templates/settings.html`)

| Selector / Element Location | Current Style / Class | Why it Breaks Dark Mode | Recommended Fix / Variable |
| :--- | :--- | :--- | :--- |
| Lines 15-19: `.badge-*` statuses | Hardcoded light backgrounds (`#f1f5f9`, `#dbeafe`, etc.) and dark text. | Stays bright light-colors in dark mode. | Use soft/semi-transparent theme classes. |
| Line 21, 23: `.db-meta`, `.db-inline-label` | `color: #6b7280;` | Hardcoded dark-gray text has low contrast in dark mode. | Use `color: var(--muted);`. |
| Line 22: `.db-meta code` | `background: #f3f4f6;` | Inline code blocks stand out as bright white rectangles. | Use `background: var(--surface-soft);`. |
| Line 26: `.field-label` | `color: #374151;` | Label text is dark gray and unreadable on dark backgrounds. | Use `color: var(--text);`. |
| Line 27: `.field-hint` | `color: #9ca3af;` | Muted hints are hardcoded gray. | Use `color: var(--muted);`. |
| Line 34: `.pw-toggle:hover` | `color: #374151;` | Hovering over the show-password eye icon turns it dark gray/invisible. | Use `color: var(--text);`. |
| Lines 41-43: `.conn-result` status strips | Hardcoded light background/border (`#f0fdf4`, `#fef2f2`, `#eff6ff`) | Test results are bright panels. Text readability is compromised. | Use soft/semi-transparent background and variable text/border. |
| Line 46: `.add-db-card` | `border: 2px dashed #d1d5db;` | The dash outline of the "Add Database" card is hardcoded to light gray. | Use `border: 2px dashed var(--border);`. |
