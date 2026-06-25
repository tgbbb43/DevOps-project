const statusEl = document.getElementById("status");

let usersById = {};
let productsById = {};

function showError(message) {
  statusEl.textContent = message;
  setTimeout(() => (statusEl.textContent = ""), 5000);
}

async function api(path, options) {
  const res = await fetch(path, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `${res.status} ${res.statusText}`);
  }
  return res.status === 204 ? null : res.json();
}

async function loadUsers() {
  const users = await api("/api/users");
  usersById = Object.fromEntries(users.map((u) => [u.id, u]));

  const list = document.getElementById("user-list");
  list.innerHTML = users.map((u) => `<li>${u.name} — ${u.email}</li>`).join("");

  const select = document.getElementById("order-user-select");
  select.innerHTML = users.map((u) => `<option value="${u.id}">${u.name}</option>`).join("");
}

async function loadProducts() {
  const products = await api("/api/products");
  productsById = Object.fromEntries(products.map((p) => [p.id, p]));

  const list = document.getElementById("product-list");
  list.innerHTML = products
    .map((p) => `<li>${p.name} — ₪${p.price.toFixed(2)} (מלאי: ${p.stock})</li>`)
    .join("");

  const select = document.getElementById("order-product-select");
  select.innerHTML = products
    .map((p) => `<option value="${p.id}">${p.name} (₪${p.price.toFixed(2)})</option>`)
    .join("");
}

async function loadOrders() {
  const orders = await api("/api/orders");
  const list = document.getElementById("order-list");
  list.innerHTML = orders
    .map((o) => {
      const userName = usersById[o.user_id]?.name || o.user_id;
      const productName = productsById[o.product_id]?.name || o.product_id;
      return `<li>${userName} הזמין ${o.quantity}x ${productName} — סה"כ ₪${o.total_price.toFixed(2)} (${o.status})</li>`;
    })
    .join("");
}

document.getElementById("user-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  try {
    await api("/api/users", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: form.get("name"), email: form.get("email") }),
    });
    e.target.reset();
    await loadUsers();
  } catch (err) {
    showError(err.message);
  }
});

document.getElementById("product-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  try {
    await api("/api/products", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: form.get("name"),
        price: parseFloat(form.get("price")),
        stock: parseInt(form.get("stock"), 10),
      }),
    });
    e.target.reset();
    await loadProducts();
  } catch (err) {
    showError(err.message);
  }
});

document.getElementById("order-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  try {
    await api("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: form.get("user_id"),
        product_id: form.get("product_id"),
        quantity: parseInt(form.get("quantity"), 10),
      }),
    });
    await Promise.all([loadProducts(), loadOrders()]);
  } catch (err) {
    showError(err.message);
  }
});

(async function init() {
  try {
    await Promise.all([loadUsers(), loadProducts()]);
    await loadOrders();
  } catch (err) {
    showError(err.message);
  }
})();
