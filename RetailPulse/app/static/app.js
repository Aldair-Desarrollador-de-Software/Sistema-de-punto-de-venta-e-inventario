"use strict";

/* ---------- Utilidades ---------- */
const $ = (sel, el = document) => el.querySelector(sel);
const fmt = new Intl.NumberFormat("es-MX", { style: "currency", currency: "MXN" });
const money = (cents) => fmt.format(cents / 100);
// Escapa todo texto que viene de la API antes de inyectarlo en HTML (previene XSS).
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const dateTime = (iso) => new Date(iso).toLocaleString("es-MX", { dateStyle: "short", timeStyle: "short" });

const state = {
  token: sessionStorage.getItem("rp_token"),
  user: JSON.parse(sessionStorage.getItem("rp_user") || "null"),
  products: [],
  cart: new Map(), // product_id -> cantidad
  payment: "efectivo",
};

function toast(msg, isError = false) {
  const el = document.createElement("div");
  el.className = "toast" + (isError ? " err" : "");
  el.textContent = msg;
  $("#toasts").append(el);
  setTimeout(() => el.remove(), 3800);
}

async function api(path, { method = "GET", body } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (state.token) headers.Authorization = "Bearer " + state.token;
  const res = await fetch("/api" + path, { method, headers, body: body ? JSON.stringify(body) : undefined });
  if (res.status === 401 && path !== "/auth/login") { logout(); throw new Error("Tu sesión expiró"); }
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    const d = data && data.detail;
    throw new Error(typeof d === "string" ? d : "Datos inválidos, revisa el formulario");
  }
  return data;
}

function openModal(html) {
  const root = $("#modal-root");
  root.innerHTML = `<div class="overlay"><div class="card modal">${html}</div></div>`;
  const close = () => (root.innerHTML = "");
  root.querySelector(".overlay").addEventListener("mousedown", (e) => { if (e.target.classList.contains("overlay")) close(); });
  return { el: root.querySelector(".modal"), close };
}

/* ---------- Gráficas SVG (sin librerías externas: funciona offline) ---------- */
function barChart(points) {
  const W = 640, H = 230, pad = { l: 8, r: 8, t: 12, b: 26 };
  const max = Math.max(...points.map((p) => p.revenue_cents), 1);
  const bw = (W - pad.l - pad.r) / points.length;
  const bars = points.map((p, i) => {
    const h = ((H - pad.t - pad.b) * p.revenue_cents) / max;
    const x = pad.l + i * bw + bw * 0.18, y = H - pad.b - h;
    const label = i % 2 === 0 ? `<text x="${x + bw * 0.32}" y="${H - 8}" text-anchor="middle">${p.day.slice(8)}/${p.day.slice(5, 7)}</text>` : "";
    return `<rect class="bar" x="${x}" y="${y}" width="${bw * 0.64}" height="${Math.max(h, 1)}" rx="4" fill="url(#g)">
      <title>${p.day}: ${money(p.revenue_cents)} · ${p.tickets} tickets</title></rect>${label}`;
  }).join("");
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Ventas por día">
    <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#7c83ff"/></linearGradient></defs>
    <line x1="0" x2="${W}" y1="${H - pad.b}" y2="${H - pad.b}" stroke="#232837"/>${bars}</svg>`;
}

function rankList(items, empty = "Sin datos") {
  if (!items.length) return `<p class="empty">${empty}</p>`;
  const max = Math.max(...items.map((i) => i.revenue_cents), 1);
  return `<div class="rank">${items.map((i) => `
    <div class="rank-row"><div class="top"><span>${esc(i.name)}</span><strong>${money(i.revenue_cents)}</strong></div>
    <div class="track"><div class="fill" style="width:${(i.revenue_cents / max) * 100}%"></div></div></div>`).join("")}</div>`;
}

/* ---------- Vistas ---------- */
const ROUTES = {
  dashboard: { label: "Dashboard", admin: true, render: viewDashboard },
  caja: { label: "Caja", render: viewPOS },
  inventario: { label: "Inventario", admin: true, render: viewInventory },
  ventas: { label: "Ventas", render: viewSales },
};

async function viewDashboard(view) {
  view.innerHTML = `<div class="page-head"><h1>Dashboard</h1><span class="muted">${new Date().toLocaleDateString("es-MX", { dateStyle: "full" })}</span></div><p class="muted">Cargando…</p>`;
  const [s, days, top, cats, low] = await Promise.all([
    api("/reports/summary"), api("/reports/sales-by-day?days=14"), api("/reports/top-products"),
    api("/reports/by-category"), api("/products/low-stock"),
  ]);
  const delta = s.revenue_yesterday_cents ? ((s.revenue_today_cents - s.revenue_yesterday_cents) / s.revenue_yesterday_cents) * 100 : null;
  const deltaHtml = delta === null ? `<span class="delta muted">sin datos de ayer</span>`
    : `<span class="delta ${delta >= 0 ? "up" : "down"}">${delta >= 0 ? "▲" : "▼"} ${Math.abs(delta).toFixed(1)}% vs. ayer</span>`;
  const kpi = (label, value, extra = "") => `<div class="card kpi"><div class="label">${label}</div><div class="value">${value}</div>${extra}</div>`;
  view.innerHTML = `
    <div class="page-head"><h1>Dashboard</h1><span class="muted">${new Date().toLocaleDateString("es-MX", { dateStyle: "full" })}</span></div>
    <section class="kpis">
      ${kpi("Ventas hoy", money(s.revenue_today_cents), deltaHtml)}
      ${kpi("Utilidad bruta hoy", money(s.profit_today_cents), `<span class="delta muted">${s.units_today} unidades</span>`)}
      ${kpi("Tickets / promedio", `${s.tickets_today} <small class="muted" style="font-size:14px">· ${money(s.avg_ticket_cents)}</small>`)}
      ${kpi("Ventas del mes", money(s.revenue_month_cents), s.low_stock_count ? `<span class="delta down">${s.low_stock_count} productos con stock bajo</span>` : `<span class="delta up">Inventario saludable</span>`)}
    </section>
    <section class="grid-2">
      <div class="card chart"><h2>Ventas · últimos 14 días</h2>${barChart(days)}</div>
      <div class="card"><h2>Top productos · 30 días</h2>${rankList(top)}</div>
    </section>
    <section class="grid-2" style="grid-template-columns:1fr 1.7fr">
      <div class="card"><h2>Ventas por categoría</h2>${rankList(cats)}</div>
      <div class="card"><h2>Alertas de stock</h2>${low.length ? `<div class="table-wrap"><table>
        <thead><tr><th>Producto</th><th class="num">Stock</th><th class="num">Mínimo</th></tr></thead><tbody>
        ${low.map((p) => `<tr><td>${esc(p.name)}</td><td class="num"><span class="chip ${p.stock === 0 ? "bad" : "warn"}">${p.stock}</span></td><td class="num">${p.min_stock}</td></tr>`).join("")}
        </tbody></table></div>` : `<p class="empty">Todo en orden 🎉</p>`}</div>
    </section>`;
}

async function viewPOS(view) {
  state.products = await api("/products");
  view.innerHTML = `
    <div class="page-head"><h1>Caja</h1></div>
    <div class="pos">
      <section>
        <div class="toolbar"><input id="search" placeholder="Buscar por nombre o SKU…" autocomplete="off"></div>
        <div class="products" id="grid"></div>
      </section>
      <aside class="card cart"><h2>Ticket actual</h2><div id="cart"></div></aside>
    </div>`;
  const drawGrid = () => {
    const q = $("#search").value.trim().toLowerCase();
    const list = state.products.filter((p) => !q || p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q));
    $("#grid").innerHTML = list.map((p) => `
      <button class="product" data-id="${p.id}" ${p.stock <= 0 ? "disabled" : ""}>
        <span class="cat">${esc(p.category)}</span><span class="name">${esc(p.name)}</span>
        <span class="price">${money(p.price_cents)}</span>
        <span class="stock">${p.stock <= 0 ? "Agotado" : p.stock + " en stock"}</span></button>`).join("") || `<p class="empty">Sin resultados</p>`;
  };
  $("#search").addEventListener("input", drawGrid);
  $("#grid").addEventListener("click", (e) => {
    const btn = e.target.closest(".product"); if (!btn) return;
    changeQty(Number(btn.dataset.id), +1);
  });
  drawGrid(); drawCart();
}

function changeQty(id, delta) {
  const p = state.products.find((x) => x.id === id); if (!p) return;
  const next = (state.cart.get(id) || 0) + delta;
  if (next > p.stock) return toast(`Solo hay ${p.stock} de “${p.name}”`, true);
  next <= 0 ? state.cart.delete(id) : state.cart.set(id, next);
  drawCart();
}

function drawCart() {
  const box = $("#cart"); if (!box) return;
  const lines = [...state.cart].map(([id, qty]) => ({ p: state.products.find((x) => x.id === id), qty })).filter((l) => l.p);
  const total = lines.reduce((s, l) => s + l.qty * l.p.price_cents, 0);
  box.innerHTML = `
    <div class="cart-lines">${lines.map(({ p, qty }) => `
      <div class="line"><div><div>${esc(p.name)}</div><div class="muted">${money(p.price_cents)} c/u</div></div>
        <strong>${money(qty * p.price_cents)}</strong>
        <div class="qty"><button data-id="${p.id}" data-d="-1" aria-label="Quitar uno">−</button><span>${qty}</span><button data-id="${p.id}" data-d="1" aria-label="Agregar uno">+</button></div></div>`).join("") || `<p class="empty">Agrega productos</p>`}</div>
    <div class="total"><span>Total</span><span>${money(total)}</span></div>
    <div class="seg">${["efectivo", "tarjeta"].map((m) => `<button data-pay="${m}" class="${state.payment === m ? "on" : ""}">${m[0].toUpperCase() + m.slice(1)}</button>`).join("")}</div>
    <button class="btn primary" id="checkout" ${lines.length ? "" : "disabled"}>Cobrar ${lines.length ? money(total) : ""}</button>`;
  box.querySelectorAll(".qty button").forEach((b) => b.addEventListener("click", () => changeQty(Number(b.dataset.id), Number(b.dataset.d))));
  box.querySelectorAll("[data-pay]").forEach((b) => b.addEventListener("click", () => { state.payment = b.dataset.pay; drawCart(); }));
  $("#checkout").addEventListener("click", checkout);
}

async function checkout() {
  const btn = $("#checkout"); btn.disabled = true;
  try {
    const sale = await api("/sales", { method: "POST", body: {
      payment_method: state.payment,
      items: [...state.cart].map(([product_id, quantity]) => ({ product_id, quantity })) } });
    state.cart.clear();
    showReceipt(sale);
    await viewPOS($("#view"));
  } catch (err) { toast(err.message, true); btn.disabled = false; }
}

function showReceipt(sale) {
  const m = openModal(`<h3>Venta #${sale.id} registrada ✅</h3><div class="receipt">
    <p class="muted">${dateTime(sale.created_at)} · ${esc(sale.cashier)} · ${esc(sale.payment_method)}</p>
    ${sale.items.map((i) => `<div class="r"><span>${i.quantity} × ${esc(i.name)}</span><span>${money(i.quantity * i.unit_price_cents)}</span></div>`).join("")}
    <div class="r total"><span>Total</span><span>${money(sale.total_cents)}</span></div></div>
    <div class="foot"><button class="btn primary" id="ok">Nueva venta</button></div>`);
  $("#ok", m.el).addEventListener("click", m.close);
}

async function viewInventory(view) {
  const render = async () => {
    const products = await api("/products");
    view.innerHTML = `
      <div class="page-head"><h1>Inventario</h1><button class="btn primary" id="new">+ Nuevo producto</button></div>
      <div class="toolbar"><input id="filter" placeholder="Filtrar…" autocomplete="off"></div>
      <div class="card table-wrap"><table><thead><tr><th>SKU</th><th>Producto</th><th>Categoría</th>
        <th class="num">Precio</th><th class="num">Costo</th><th class="num">Margen</th><th class="num">Stock</th><th></th></tr></thead>
        <tbody id="rows"></tbody></table></div>`;
    const draw = () => {
      const q = $("#filter").value.trim().toLowerCase();
      const list = products.filter((p) => !q || (p.name + p.sku + p.category).toLowerCase().includes(q));
      $("#rows").innerHTML = list.map((p) => {
        const margin = p.price_cents ? ((p.price_cents - p.cost_cents) / p.price_cents) * 100 : 0;
        const cls = p.stock === 0 ? "bad" : p.stock <= p.min_stock ? "warn" : "ok";
        return `<tr><td><code>${esc(p.sku)}</code></td><td>${esc(p.name)}</td><td>${esc(p.category)}</td>
          <td class="num">${money(p.price_cents)}</td><td class="num">${money(p.cost_cents)}</td><td class="num">${margin.toFixed(0)}%</td>
          <td class="num"><span class="chip ${cls}">${p.stock}</span></td>
          <td><div class="actions"><button class="btn small" data-edit="${p.id}">Editar</button><button class="btn small danger" data-del="${p.id}">Baja</button></div></td></tr>`;
      }).join("") || `<tr><td colspan="8" class="empty">Sin productos</td></tr>`;
    };
    $("#filter").addEventListener("input", draw);
    $("#new").addEventListener("click", () => productForm(null, render));
    $("#rows").addEventListener("click", async (e) => {
      const edit = e.target.closest("[data-edit]"), del = e.target.closest("[data-del]");
      if (edit) productForm(products.find((p) => p.id === Number(edit.dataset.edit)), render);
      if (del && confirm("¿Dar de baja este producto? El historial de ventas se conserva.")) {
        try { await api(`/products/${del.dataset.del}`, { method: "DELETE" }); toast("Producto dado de baja"); render(); }
        catch (err) { toast(err.message, true); }
      }
    });
    draw();
  };
  await render();
}

function productForm(p, onDone) {
  const v = (x, d = "") => (x === null || x === undefined ? d : esc(x));
  const m = openModal(`<h3>${p ? "Editar" : "Nuevo"} producto</h3><form id="pf">
    <div class="row"><label>SKU<input name="sku" required maxlength="32" value="${v(p?.sku)}"></label>
    <label>Categoría<input name="category" required maxlength="60" value="${v(p?.category)}"></label></div>
    <label>Nombre<input name="name" required maxlength="120" value="${v(p?.name)}"></label>
    <div class="row"><label>Precio (MXN)<input name="price" type="number" step="0.01" min="0" required value="${p ? p.price_cents / 100 : ""}"></label>
    <label>Costo (MXN)<input name="cost" type="number" step="0.01" min="0" required value="${p ? p.cost_cents / 100 : ""}"></label></div>
    <div class="row"><label>Stock<input name="stock" type="number" min="0" step="1" required value="${v(p?.stock, 0)}"></label>
    <label>Stock mínimo<input name="min" type="number" min="0" step="1" required value="${v(p?.min_stock, 5)}"></label></div>
    <p class="error" id="pf-err"></p>
    <div class="foot"><button type="button" class="btn ghost" id="cancel">Cancelar</button><button class="btn primary">Guardar</button></div></form>`);
  $("#cancel", m.el).addEventListener("click", m.close);
  $("#pf", m.el).addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = new FormData(e.target);
    const body = { sku: f.get("sku").trim(), name: f.get("name").trim(), category: f.get("category").trim(),
      price_cents: Math.round(Number(f.get("price")) * 100), cost_cents: Math.round(Number(f.get("cost")) * 100),
      stock: Number(f.get("stock")), min_stock: Number(f.get("min")) };
    try {
      await api(p ? `/products/${p.id}` : "/products", { method: p ? "PUT" : "POST", body });
      m.close(); toast("Producto guardado"); onDone();
    } catch (err) { $("#pf-err", m.el).textContent = err.message; }
  });
}

async function viewSales(view) {
  const sales = await api("/sales?limit=100");
  view.innerHTML = `<div class="page-head"><h1>Ventas</h1><span class="muted">${sales.length} más recientes</span></div>
    <div class="card table-wrap"><table><thead><tr><th>#</th><th>Fecha</th><th>Cajero</th><th>Pago</th><th class="num">Artículos</th><th class="num">Total</th></tr></thead><tbody>
    ${sales.map((s) => `<tr class="clickable" data-id="${s.id}"><td>${s.id}</td><td>${dateTime(s.created_at)}</td><td>${esc(s.cashier)}</td>
      <td><span class="chip">${esc(s.payment_method)}</span></td><td class="num">${s.items.reduce((n, i) => n + i.quantity, 0)}</td><td class="num"><strong>${money(s.total_cents)}</strong></td></tr>`).join("")
      || `<tr><td colspan="6" class="empty">Aún no hay ventas</td></tr>`}</tbody></table></div>`;
  view.querySelector("tbody").addEventListener("click", (e) => {
    const row = e.target.closest("tr[data-id]"); if (!row) return;
    const sale = sales.find((s) => s.id === Number(row.dataset.id));
    const m = openModal(`<h3>Ticket #${sale.id}</h3><div class="receipt"><p class="muted">${dateTime(sale.created_at)} · ${esc(sale.cashier)}</p>
      ${sale.items.map((i) => `<div class="r"><span>${i.quantity} × ${esc(i.name)}</span><span>${money(i.quantity * i.unit_price_cents)}</span></div>`).join("")}
      <div class="r total"><span>Total</span><span>${money(sale.total_cents)}</span></div></div>
      <div class="foot"><button class="btn" id="x">Cerrar</button></div>`);
    $("#x", m.el).addEventListener("click", m.close);
  });
}

/* ---------- Router y sesión ---------- */
function allowedRoutes() {
  return Object.entries(ROUTES).filter(([, r]) => !r.admin || state.user?.role === "admin");
}

async function navigate() {
  if (!state.token) return showLogin();
  const allowed = allowedRoutes();
  let name = location.hash.slice(1);
  if (!allowed.some(([k]) => k === name)) name = allowed[0][0];
  $("#nav").innerHTML = allowed.map(([k, r]) => `<a href="#${k}" class="${k === name ? "active" : ""}">${r.label}</a>`).join("");
  const view = $("#view");
  try { await ROUTES[name].render(view); }
  catch (err) { view.innerHTML = `<div class="card"><p class="error">${esc(err.message)}</p></div>`; }
}

function showApp() {
  $("#login").classList.add("hidden"); $("#app").classList.remove("hidden");
  $("#user-name").textContent = state.user.username;
  $("#user-role").textContent = state.user.role === "admin" ? "admin" : "cajero";
  navigate();
}

function showLogin() {
  $("#app").classList.add("hidden"); $("#login").classList.remove("hidden");
}

function logout() {
  sessionStorage.clear(); state.token = null; state.user = null; state.cart.clear(); showLogin();
}

$("#login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = new FormData(e.target), err = $("#login-error"); err.textContent = "";
  try {
    const r = await api("/auth/login", { method: "POST", body: { username: f.get("username").trim(), password: f.get("password") } });
    state.token = r.access_token; state.user = { username: r.username, role: r.role };
    sessionStorage.setItem("rp_token", state.token); sessionStorage.setItem("rp_user", JSON.stringify(state.user));
    e.target.reset(); showApp();
  } catch (ex) { err.textContent = ex.message; }
});
$("#logout").addEventListener("click", logout);
window.addEventListener("hashchange", () => state.token && navigate());
state.token && state.user ? showApp() : showLogin();
