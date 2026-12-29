// Find a ride page (FR10, FR11, FR12). Owner: Subhan.

async function start() {
  await setupPage();
  const areas = await api("/api/areas");
  document.getElementById("area").innerHTML = areas.map((a) => `<option>${esc(a)}</option>`).join("");
  // Tomorrow's date as the default
  const tomorrow = new Date(Date.now() + 24 * 60 * 60 * 1000);
  document.getElementById("date").value = tomorrow.toISOString().slice(0, 10);
}

document.getElementById("search-form").onsubmit = async (event) => {
  event.preventDefault();
  const params = new URLSearchParams({
    area: document.getElementById("area").value,
    date: document.getElementById("date").value,
    from: document.getElementById("from").value,
    to: document.getElementById("to").value,
    seats: document.getElementById("seats").value,
  });
  try {
    const rides = await api("/api/search?" + params);
    document.getElementById("message").innerHTML = "";
    showResults(rides);
  } catch (error) {
    showMessage("message", error.message, true);
    document.getElementById("results").innerHTML = "";
  }
};

function showResults(rides) {
  const box = document.getElementById("results");
  if (rides.length === 0) {
    box.innerHTML = '<p class="muted">No rides found. Try another time or area.</p>';
    return;
  }
  box.innerHTML = rides.map((r) => `
    <div class="card">
      <b>${esc(r.origin)} → ${esc(r.destination)}</b><br>
      ${esc(r.departure_time)} · ${r.seats_available} seat(s) left · <b>Rs ${r.price}</b> per seat<br>
      Driver: ${esc(r.driver_name)} <span class="badge approved">Verified</span>
      ${r.rating_count > 0 ? `★ ${r.driver_rating} (${r.rating_count} review${r.rating_count === 1 ? "" : "s"})` : '<span class="muted">No reviews yet</span>'}<br>
      <span class="muted">Car: ${esc(r.colour)} ${esc(r.make)} ${esc(r.model)}</span><br>
      <button onclick="requestSeat(${r.id})">Request seat(s)</button>
    </div>`).join("");
}

async function requestSeat(routeId) {
  const seats = parseInt(document.getElementById("seats").value, 10);
  try {
    await api("/api/bookings", "POST", { route_id: routeId, seats: seats });
    showMessage("message", "Request sent! The driver will accept or decline it. See My bookings.");
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

start();
