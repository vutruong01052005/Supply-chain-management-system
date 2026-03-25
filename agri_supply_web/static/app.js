const state = { farmers: [], products: [], warehouses: [], batches: [], shipments: [], alerts: [], dashboard: null };

const endpoint = (path) => `/api${path}`;

async function apiFetch(path, options = {}) {
  const response = await fetch(endpoint(path), { headers: { "Content-Type": "application/json" }, ...options });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || "Có lỗi xảy ra");
  return payload;
}

function toIsoLocal(value) {
  if (!value) return null;
  return new Date(value).toISOString();
}

function showToast(message, isError = false) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.remove("hidden");
  toast.style.background = isError ? "#7f1d1d" : "#20332a";
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => toast.classList.add("hidden"), 2600);
}

function renderStats() {
  const grid = document.getElementById("stats-grid");
  const dashboard = state.dashboard;
  if (!dashboard) return;
  const cards = [["Nông hộ", dashboard.total_farmers], ["Sản phẩm", dashboard.total_products], ["Lô hàng", dashboard.total_batches], ["Vận chuyển", dashboard.total_shipments], ["Tổng sản lượng", `${dashboard.total_harvest_kg} kg`]];
  grid.innerHTML = cards.map(([label, value]) => `<article class="stat-card"><div class="label">${label}</div><div class="value">${value}</div></article>`).join("");
}

function renderAlerts() {
  const container = document.getElementById("alerts-list");
  if (!state.alerts.length) {
    container.innerHTML = "<div class='alert-item'>Không có cảnh báo nào trong dữ liệu hiện tại.</div>";
    return;
  }
  container.innerHTML = state.alerts.map((item) => `<div class="alert-item"><strong>${item.batch_id} - ${item.product_name}</strong><div>${item.message}</div><small>${item.timestamp}</small></div>`).join("");
}

function buildTable(columns, rows) {
  const header = columns.map((col) => `<th>${col.label}</th>`).join("");
  const body = rows.map((row) => `<tr>${columns.map((col) => `<td>${row[col.key] ?? ""}</td>`).join("")}</tr>`).join("");
  return `<table><thead><tr>${header}</tr></thead><tbody>${body}</tbody></table>`;
}

function renderTables() {
  document.getElementById("farmers-table").innerHTML = buildTable([{ key: "farmer_id", label: "Mã" }, { key: "name", label: "Nông hộ" }, { key: "location", label: "Khu vực" }, { key: "farm_size_hectare", label: "Hecta" }], state.farmers);
  document.getElementById("products-table").innerHTML = buildTable([{ key: "product_id", label: "Mã" }, { key: "name", label: "Sản phẩm" }, { key: "category", label: "Danh mục" }], state.products);
  document.getElementById("warehouses-table").innerHTML = buildTable([{ key: "warehouse_id", label: "Mã" }, { key: "name", label: "Kho" }, { key: "location", label: "Địa điểm" }, { key: "capacity_kg", label: "Sức chứa" }], state.warehouses);
  document.getElementById("batches-table").innerHTML = buildTable([{ key: "batch_id", label: "Lô hàng" }, { key: "product_name", label: "Sản phẩm" }, { key: "farmer_name", label: "Nông hộ" }, { key: "warehouse_name", label: "Kho" }, { key: "quantity_kg", label: "Kg" }, { key: "current_status", label: "Trạng thái" }], state.batches);
  document.getElementById("shipments-table").innerHTML = buildTable([{ key: "shipment_id", label: "Mã đơn" }, { key: "batch_id", label: "Lô hàng" }, { key: "origin", label: "Nơi đi" }, { key: "destination", label: "Nơi đến" }, { key: "status", label: "Trạng thái" }], state.shipments);
}

async function loadAll() {
  const [dashboard, farmers, products, warehouses, batches, shipments, alerts] = await Promise.all([apiFetch("/dashboard"), apiFetch("/farmers"), apiFetch("/products"), apiFetch("/warehouses"), apiFetch("/batches"), apiFetch("/shipments"), apiFetch("/alerts")]);
  state.dashboard = dashboard;
  state.farmers = farmers;
  state.products = products;
  state.warehouses = warehouses;
  state.batches = batches;
  state.shipments = shipments;
  state.alerts = alerts;
  renderStats();
  renderAlerts();
  renderTables();
}

function serializeForm(form) {
  return Object.fromEntries(new FormData(form).entries());
}

async function submitForm(path, payload, form, successMessage) {
  try {
    await apiFetch(path, { method: "POST", body: JSON.stringify(payload) });
    showToast(successMessage);
    form.reset();
    await loadAll();
  } catch (error) {
    showToast(error.message, true);
  }
}

function bindForms() {
  document.getElementById("seed-button").addEventListener("click", async () => {
    try {
      const result = await apiFetch("/seed", { method: "POST" });
      showToast(result.message);
      await loadAll();
    } catch (error) {
      showToast(error.message, true);
    }
  });

  document.getElementById("refresh-button").addEventListener("click", async () => {
    try {
      await loadAll();
      showToast("Đã làm mới dashboard");
    } catch (error) {
      showToast(error.message, true);
    }
  });

  document.getElementById("trace-button").addEventListener("click", async () => {
    const batchId = document.getElementById("trace-batch-id").value.trim();
    if (!batchId) return showToast("Nhập mã lô hàng để truy xuất", true);
    try {
      const trace = await apiFetch(`/batches/${batchId}/trace`);
      document.getElementById("trace-result").textContent = JSON.stringify(trace, null, 2);
    } catch (error) {
      showToast(error.message, true);
    }
  });

  document.getElementById("farmer-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const payload = serializeForm(form);
    payload.farm_size_hectare = Number(payload.farm_size_hectare);
    payload.certifications = payload.certifications ? payload.certifications.split(",").map((item) => item.trim()).filter(Boolean) : [];
    await submitForm("/farmers", payload, form, "Đã thêm nông hộ");
  });

  document.getElementById("product-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const payload = serializeForm(form);
    payload.target_temperature_c = [Number(payload.temp_min), Number(payload.temp_max)];
    payload.target_humidity_pct = [Number(payload.humidity_min), Number(payload.humidity_max)];
    delete payload.temp_min; delete payload.temp_max; delete payload.humidity_min; delete payload.humidity_max;
    await submitForm("/products", payload, form, "Đã thêm sản phẩm");
  });

  document.getElementById("warehouse-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const payload = serializeForm(form);
    payload.capacity_kg = Number(payload.capacity_kg);
    await submitForm("/warehouses", payload, form, "Đã thêm kho");
  });

  document.getElementById("batch-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const payload = serializeForm(form);
    payload.quantity_kg = Number(payload.quantity_kg);
    payload.sensor_readings = [];
    payload.events = [{ timestamp: new Date(`${payload.harvest_date}T06:00:00`).toISOString(), status: payload.current_status, note: "Tạo mới lô hàng trên hệ thống", location: payload.warehouse_id }];
    await submitForm("/batches", payload, form, "Đã thêm lô hàng");
  });

  document.getElementById("shipment-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const payload = serializeForm(form);
    payload.departure_time = toIsoLocal(payload.departure_time);
    payload.expected_arrival_time = toIsoLocal(payload.expected_arrival_time);
    await submitForm("/shipments", payload, form, "Đã tạo đơn vận chuyển");
  });

  document.getElementById("shipment-status-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const payload = serializeForm(form);
    const shipmentId = payload.shipment_id;
    delete payload.shipment_id;
    payload.actual_arrival_time = toIsoLocal(payload.actual_arrival_time);
    try {
      await apiFetch(`/shipments/${shipmentId}/status`, { method: "PATCH", body: JSON.stringify(payload) });
      showToast("Đã cập nhật trạng thái đơn vận chuyển");
      form.reset();
      await loadAll();
    } catch (error) {
      showToast(error.message, true);
    }
  });
}

window.addEventListener("DOMContentLoaded", async () => {
  bindForms();
  try {
    await loadAll();
  } catch (error) {
    showToast("Hãy nạp dữ liệu mẫu để bắt đầu", true);
  }
});

