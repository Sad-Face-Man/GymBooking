// === Настройки ===
const API_BASE = "/api";
const STORAGE_TOKEN_KEY = "jwt_access";

// === Утилиты ===
const $ = (sel) => document.querySelector(sel);
const msg = (t, isError = false) => {
  const el = $("#msg");
  if (!el) return;
  el.textContent = t || "";
  el.style.color = isError ? "#ff9b9b" : "var(--muted)";
};
const adminMsg = (t) => { const el = $("#adminMsg"); if (el) el.textContent = t || ""; };
// datetime-local → ISO (поддержка "YYYY-MM-DDTHH:mm" и "YYYY-MM-DD HH:mm")
function isoFromLocal(value){
  if (!value) return null;
  const v = value.replace(" ", "T");
  const d = new Date(v);
  if (isNaN(d)) return null;
  return d.toISOString();
}
const fmtTime = (iso) => new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
const hasToken = () => !!localStorage.getItem(STORAGE_TOKEN_KEY);

function saveToken(token) { localStorage.setItem(STORAGE_TOKEN_KEY, token); }
function loadToken() { return localStorage.getItem(STORAGE_TOKEN_KEY); }
function clearToken() { localStorage.removeItem(STORAGE_TOKEN_KEY); }

async function api(path, options = {}) {
  const token = loadToken();
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    let text; try { text = await res.text(); } catch {}
    throw new Error(`HTTP ${res.status}: ${text || res.statusText}`);
  }
  if (res.status === 204) return null;
  const ct = res.headers.get("content-type") || "";
  return ct.includes("application/json") ? await res.json() : await res.text();
}

// === Аутентификация ===
async function login(email, password) {
  let data;
  try {
    data = await api("/auth/token/", { method: "POST", body: JSON.stringify({ email, password }) });
  } catch (_) {
    data = await api("/auth/token/", { method: "POST", body: JSON.stringify({ username: email, password }) });
  }
  if (!data || !data.access) throw new Error("Не получен access token");
  saveToken(data.access);
  await loadMe();
  msg("Вход выполнен");
}

async function register(email, password, fullName) {
  const { accessToken } = await api("/auth/register/", { method: "POST", body: JSON.stringify({ email, password, fullName }) });
  if (accessToken) saveToken(accessToken); else await login(email, password);
  await loadMe();
  msg("Регистрация выполнена");
}

async function loadMe() {
  try {
    const me = await api("/users/me/");
    $("#meInfo").textContent = `${me.fullName || me.email} [${me.role}]`;
    $("#authLoggedOut").classList.add("hidden");
    $("#authLoggedIn").classList.remove("hidden");
    $("#btnLoadBookings").disabled = false;

    await loadFacilities();
    await loadHalls();
    await refreshAdminHalls();
    await loadBookings();
  } catch {
    $("#authLoggedOut").classList.remove("hidden");
    $("#authLoggedIn").classList.add("hidden");
    $("#btnLoadBookings").disabled = true;
    msg("Требуется вход");
  }
}

function logout() {
  clearToken();
  $("#authLoggedOut").classList.remove("hidden");
  $("#authLoggedIn").classList.add("hidden");
  $("#meInfo").textContent = "";
  $("#bookingsList").innerHTML = "";
  $("#btnLoadBookings").disabled = true;
  msg("Вы вышли");
}

// === Каталог ===
async function loadFacilities() {
  const data = await api("/facilities/");
  const sel = $("#facilitySelect");
  sel.innerHTML = "";
  data.forEach((f) => {
    const opt = document.createElement("option");
    opt.value = f.id;
    opt.textContent = `${f.name} — ${f.address}`;
    sel.appendChild(opt);
  });
  if (data.length) sel.value = data[0].id;
}

async function loadHalls() {
  const facilityId = $("#facilitySelect").value;
  const data = await api(`/halls/${facilityId ? `?facilityId=${encodeURIComponent(facilityId)}` : ""}`);
  const hallSel = $("#hallSelect");
  hallSel.innerHTML = "";
  data.forEach((h) => {
    const opt = document.createElement("option");
    opt.value = h.id;
    opt.textContent = `${h.name} (${h.category})`;
    hallSel.appendChild(opt);
  });
}

// === Слоты ===
async function loadSlots() {
  const hallId = $("#hallSelect").value;
  const date = $("#dateInput").value;
  if (!hallId || !date) { msg("Укажи зал и дату", true); return; }

  const data = await api(`/slots/?hallId=${encodeURIComponent(hallId)}&date=${encodeURIComponent(date)}`);
  const box = $("#slotsList");
  box.innerHTML = "";
  if (!data.length) {
    box.innerHTML = `<div class="muted">На выбранную дату слотов нет</div>`;
    msg("Слотов: 0");
    return;
  }
  msg(`Слотов: ${data.length}`);
  data.forEach((s) => {
    const row = document.createElement("div");
    row.className = "slot";

    const hallName = s.hall?.name ?? "Неизвестный зал";
    const facilityName = s.hall?.facility?.name ? `, ${s.hall.facility.name}` : "";

    const left = document.createElement("div");
    left.innerHTML =
      `<div><strong>${hallName}${facilityName}</strong></div>
       <div class="muted">${fmtTime(s.start_at)}–${fmtTime(s.end_at)}</div>`;

    const right = document.createElement("div");
    const badge = document.createElement("span");
    badge.className = `badge ${s.status}`;
    badge.textContent = s.status;
    right.appendChild(badge);

    if (s.status === "open") {
      const btn = document.createElement("button");
      btn.textContent = "Забронировать";
      btn.onclick = () => createBooking(s.hall?.id || hallId, s.id);
      right.appendChild(btn);
    }

    row.append(left, right);
    box.appendChild(row);
  });
}

// === Бронирования ===
async function createBooking(hallId, slotId) {
  if (!hasToken()) { msg("Сначала войдите в систему", true); return; }
  try {
    await api("/bookings/", { method: "POST", body: JSON.stringify({ hallId, slotId, comment: "" }) });
    msg("Бронь создана");
    await loadBookings();
  } catch (e) {
    msg(e.message, true);
  }
}

async function loadBookings() {
  if (!hasToken()) { msg("Сначала войдите в систему", true); return; }
  const date = $("#bookDateFilter").value;
  const path = `/bookings/${date ? `?date=${encodeURIComponent(date)}` : ""}`;
  const data = await api(path);
  const box = $("#bookingsList");
  box.innerHTML = "";
  if (!data.length) {
    box.innerHTML = `<div class="muted">Нет бронирований</div>`;
    return;
  }
  data.forEach((b) => {
    const row = document.createElement("div");
    row.className = "slot";

    const hallName = b.hall?.name ?? "Неизвестный зал";
    const facilityName = b.hall?.facility?.name ? `, ${b.hall.facility.name}` : "";
    const start = b.time_slot?.start_at ? fmtTime(b.time_slot.start_at) : "";
    const end = b.time_slot?.end_at ? fmtTime(b.time_slot.end_at) : "";

    const left = document.createElement("div");
    left.innerHTML =
      `<div><strong>${hallName}${facilityName}</strong></div>
       <div class="muted">${start && end ? `${start}–${end}` : ""}</div>`;

    const right = document.createElement("div");
    const badge = document.createElement("span");
    badge.className = `badge ${b.status}`;
    badge.textContent = b.status;
    right.appendChild(badge);

    // только отмена
    const btnDel = document.createElement("button");
    btnDel.className = "danger";
    btnDel.textContent = "Отменить";
    btnDel.onclick = () => deleteBooking(b.id);
    right.appendChild(btnDel);

    row.append(left, right);
    box.appendChild(row);
  });
}

async function deleteBooking(id) {
  if (!hasToken()) { msg("Сначала войдите в систему", true); return; }
  try {
    await api(`/bookings/${id}/`, { method: "DELETE" });
    msg("Бронь отменена");
    await loadBookings();
  } catch (e) {
    msg(e.message, true);
  }
}

// === Админ ===
async function refreshAdminHalls() {
  const sel = $("#adminHall");
  if (!sel) return;
  const halls = await api("/halls/");
  sel.innerHTML = "";
  halls.forEach((h) => {
    const opt = document.createElement("option");
    opt.value = h.id;
    opt.textContent = `${h.name} (${h.category})`;
    sel.appendChild(opt);
  });
}

async function adminCreateSlot() {
  if (!hasToken()) { adminMsg("Нужно войти"); return; }
  const hallId = $("#adminHall").value;
  const startVal = $("#adminStart").value;
  const endVal = $("#adminEnd").value;
  const startISO = isoFromLocal(startVal);
  const endISO = isoFromLocal(endVal);
  if (!hallId) { adminMsg("Выбери зал"); return; }
  if (!startISO || !endISO) { adminMsg("Укажи корректные дату и время"); return; }
  try {
    await api("/admin/slots/", {
      method: "POST",
      body: JSON.stringify({ hallId, start_at: startISO, end_at: endISO })
    });
    adminMsg("Слот создан");
  } catch (e) { adminMsg(e.message); }
}

async function adminPatchSlot() {
  if (!hasToken()) { adminMsg("Нужно войти"); return; }
  const id = $("#adminSlotId").value;
  const status = $("#adminSlotStatus").value;
  if (!id) { adminMsg("Укажи slotId"); return; }
  try {
    await api(`/admin/slots/${id}/`, { method: "PATCH", body: JSON.stringify({ status }) });
    adminMsg("Статус обновлён");
  } catch (e) { adminMsg(e.message); }
}

async function adminDeleteSlot() {
  if (!hasToken()) { adminMsg("Нужно войти"); return; }
  const id = $("#adminSlotId").value;
  if (!id) { adminMsg("Укажи slotId"); return; }
  try {
    await api(`/admin/slots/${id}/`, { method: "DELETE" });
    adminMsg("Слот удалён");
  } catch (e) { adminMsg(e.message); }
}

// === Инициализация ===
window.addEventListener("DOMContentLoaded", async () => {
  // auth
  $("#btnLogin").onclick = async () => {
    try { await login($("#email").value, $("#password").value); }
    catch (e) { msg(e.message, true); }
  };
  $("#btnRegister").onclick = async () => {
    try { await register($("#email").value, $("#password").value, $("#email").value); }
    catch (e) { msg(e.message, true); }
  };
  $("#btnLogout").onclick = logout;

  // catalog/schedule
  $("#facilitySelect").onchange = loadHalls;
  $("#btnLoadSlots").onclick = loadSlots;

  // bookings
  $("#btnLoadBookings").onclick = loadBookings;

  // admin
  $("#btnAdminCreateSlot").onclick = adminCreateSlot;
  $("#btnAdminPatchSlot").onclick = adminPatchSlot;
  $("#btnAdminDeleteSlot").onclick = adminDeleteSlot;

  // автологин по сохранённому токену + каталог для гостей
  await loadMe();
  await loadFacilities();
  await loadHalls();
});
