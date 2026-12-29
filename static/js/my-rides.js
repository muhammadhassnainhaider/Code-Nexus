// My rides page: offer a ride and see my rides (FR7, FR8). Owner: Subhan.

async function start() {
  const user = await setupPage();
  if (user && user.driver_status !== "approved") {
    document.getElementById("ride-form").innerHTML =
      '<p>You need to be an approved driver to offer rides. <a href="/static/driver.html">Apply here</a>.</p>';
  } else {
    const areas = await api("/api/areas");
    document.getElementById("pickup-area").innerHTML = areas.map((a) => `<option>${esc(a)}</option>`).join("");
    const tomorrow = new Date(Date.now() + 24 * 60 * 60 * 1000);
    document.getElementById("date").value = tomorrow.toISOString().slice(0, 10);
  }
  loadRides();
}

document.getElementById("ride-form").onsubmit = async (event) => {
  event.preventDefault();
  try {
    await api("/api/routes", "POST", {
      origin: document.getElementById("origin").value,
      destination: document.getElementById("destination").value,
      pickup_area: document.getElementById("pickup-area").value,
      departure_time: document.getElementById("date").value + " " + document.getElementById("time").value,
      seats: parseInt(document.getElementById("seats").value, 10),
      price: parseInt(document.getElementById("price").value, 10),
    });
    showMessage("message", "Ride published.");
    loadRides();
  } catch (error) {
    showMessage("message", error.message, true);
  }
};

async function loadRides() {
  const rides = await api("/api/routes/mine");
  const box = document.getElementById("rides");
  if (rides.length === 0) {
    box.innerHTML = '<p class="muted">You have not offered any rides yet.</p>';
    return;
  }
  box.innerHTML = rides.map((r) => `
    <div class="card">
      <b>${esc(r.origin)} → ${esc(r.destination)}</b> <span class="badge ${r.status}">${r.status}</span><br>
      ${esc(r.departure_time)} · pickup: ${esc(r.pickup_area)} · ${r.seats_available}/${r.seats_total} seats free · Rs ${r.price}<br>
      <a href="/static/requests.html?route=${r.id}"><button>See requests</button></a>
      ${r.status === "active" ? `<button class="red" onclick="cancelRide(${r.id})">Cancel ride</button>` : ""}
    </div>`).join("");
}

async function cancelRide(id) {
  if (!confirm("Cancel this ride? Riders will be told.")) return;
  try {
    await api(`/api/routes/${id}/cancel`, "POST");
    showMessage("message", "Ride cancelled.");
    loadRides();
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

start();
