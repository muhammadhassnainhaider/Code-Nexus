
async function start() {
  await setupPage();
  loadAll();
}

function loadAll() {
  loadDrivers();
  loadSos();
  loadReports();
  loadUsers();
}

async function loadDrivers() {
  const drivers = await api("/api/admin/drivers");
  document.getElementById("drivers").innerHTML = drivers.length === 0
    ? '<p class="muted">Nobody is waiting.</p>'
    : drivers.map((d) => `
      <div class="card">
        <b>${esc(d.name)}</b> (${esc(d.email)})<br>
        Licence: ${esc(d.licence_number)} · Car: ${esc(d.colour)} ${esc(d.make)} ${esc(d.model)}, ${esc(d.plate)}, ${d.seats} seats<br>
        <button onclick="decide(${d.id}, 'approve')">Approve</button>
        <button class="red" onclick="decide(${d.id}, 'reject')">Reject</button>
      </div>`).join("");
}

async function decide(userId, action) {
  let body = {};
  if (action === "reject") {
    const reason = prompt("Why are you rejecting this driver?");
    if (!reason) return;
    body = { reason: reason };
  }
  try {
    await api(`/api/admin/drivers/${userId}/${action}`, "POST", body);
    showMessage("message", action === "approve" ? "Driver approved." : "Driver rejected.");
    loadAll();
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

async function loadSos() {
  try {
    const alerts = await api("/api/admin/sos");
    document.getElementById("sos").innerHTML = alerts.length === 0
      ? '<p class="muted">No SOS alerts.</p>'
      : alerts.map((s) => `
        <div class="card" style="border-color:#dc2626">
          <b>${esc(s.user_name)}</b> (phone ${esc(s.phone)}) pressed SOS at ${esc(s.created_at)}<br>
          Ride: ${esc(s.origin)} → ${esc(s.destination)}, ${esc(s.departure_time)}
        </div>`).join("");
  } catch (error) {
    document.getElementById("sos").innerHTML = '<p class="muted">Not available yet.</p>';
  }
}

async function loadReports() {
  try {
    const reports = await api("/api/admin/reports");
    document.getElementById("reports").innerHTML = reports.length === 0
      ? '<p class="muted">No open reports.</p>'
      : reports.map((r) => `
        <div class="card">
          <b>${esc(r.reporter)}</b> reported <b>${esc(r.reported)}</b>: ${esc(r.reason)}<br>
          <button class="red" onclick="setSuspended(${r.reported_id}, true)">Suspend ${esc(r.reported)}</button>
          <button class="grey" onclick="closeReport(${r.id})">Close report</button>
        </div>`).join("");
  } catch (error) {
    document.getElementById("reports").innerHTML = '<p class="muted">Not available yet.</p>';
  }
}

async function closeReport(id) {
  await api(`/api/admin/reports/${id}/close`, "POST");
  loadAll();
}

async function loadUsers() {
  const users = await api("/api/admin/users");
  document.getElementById("users").innerHTML = users.map((u) => `
    <div class="card">
      ${esc(u.name)} · ${esc(u.email)} · driver: ${u.driver_status}
      ${u.is_suspended ? '<span class="badge cancelled">suspended</span>' : ""}
      ${u.role === "admin" ? '<span class="badge">admin</span>' : u.is_suspended
        ? `<button class="grey" onclick="setSuspended(${u.id}, false)">Unsuspend</button>`
        : `<button class="red" onclick="setSuspended(${u.id}, true)">Suspend</button>`}
    </div>`).join("");
}

async function setSuspended(userId, suspend) {
  try {
    await api(`/api/admin/users/${userId}/${suspend ? "suspend" : "unsuspend"}`, "POST");
    showMessage("message", suspend ? "User suspended." : "User can log in again.");
    loadAll();
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

start();
