// Safety page: SOS button and reporting a user (FR15, FR16). Owner: Abdullah.

async function start() {
  await setupPage();
  const bookings = await api("/api/bookings/mine");
  const accepted = bookings.filter((b) => b.status === "accepted");
  document.getElementById("rides").innerHTML = accepted.length === 0
    ? '<p class="muted">You have no accepted rides.</p>'
    : accepted.map((b) => `
      <div class="card">
        <b>${esc(b.origin)} → ${esc(b.destination)}</b>, ${esc(b.departure_time)}, driver ${esc(b.driver_name)}<br>
        <button class="red" onclick="sos(${b.id})">SOS</button>
      </div>`).join("");

  // People you can report: drivers you have booked with
  const drivers = {};
  for (const b of bookings) drivers[b.driver_id] = b.driver_name;
  document.getElementById("report-user").innerHTML = Object.entries(drivers)
    .map(([id, name]) => `<option value="${id}">${esc(name)}</option>`).join("");
}

async function sos(bookingId) {
  if (!confirm("Send an SOS alert to the admins?")) return;
  try {
    const result = await api("/api/sos", "POST", { booking_id: bookingId });
    showMessage("message", result.message);
    document.getElementById("numbers").innerHTML = result.emergency_numbers
      .map((n) => `<a class="call" href="tel:${n.number}">Call ${esc(n.name)} (${n.number})</a>`).join("");
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

document.getElementById("report-form").onsubmit = async (event) => {
  event.preventDefault();
  try {
    await api("/api/reports", "POST", {
      user_id: parseInt(document.getElementById("report-user").value, 10),
      reason: document.getElementById("reason").value,
    });
    showMessage("message", "Report sent to the admins.");
    document.getElementById("reason").value = "";
  } catch (error) {
    showMessage("message", error.message, true);
  }
};

start();
