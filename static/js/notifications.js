
async function start() {
  await setupPage();
  loadNotifications();
}

async function loadNotifications() {
  const list = await api("/api/notifications");
  document.getElementById("list").innerHTML = list.length === 0
    ? '<p class="muted">No notifications yet.</p>'
    : list.map((n) => `
      <div class="card" style="${n.is_read ? "opacity:0.6" : "border-color:#1f6feb"}">
        ${esc(n.message)}<br><span class="muted">${esc(n.created_at)}</span>
      </div>`).join("");
}

document.getElementById("read-all").onclick = async () => {
  await api("/api/notifications/read", "POST");
  loadNotifications();
};

start();
