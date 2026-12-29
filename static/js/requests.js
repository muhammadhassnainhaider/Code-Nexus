// Seat requests page: the driver accepts or declines, and rates riders (FR9, FR13). Owner: Hanzla.

const routeId = new URLSearchParams(window.location.search).get("route");

async function start() {
  await setupPage();
  loadRequests();
}

async function loadRequests() {
  const box = document.getElementById("requests");
  try {
    const requests = await api(`/api/routes/${routeId}/requests`);
    if (requests.length === 0) {
      box.innerHTML = '<p class="muted">No requests yet.</p>';
      return;
    }
    box.innerHTML = requests.map((b) => `
      <div class="card">
        <b>${esc(b.rider_name)}</b> wants ${b.seats} seat(s) <span class="badge ${b.status}">${b.status}</span><br>
        ${b.status === "pending" ? `
          <button onclick="answer(${b.id}, 'accept')">Accept</button>
          <button class="grey" onclick="answer(${b.id}, 'decline')">Decline</button>` : ""}
        ${b.status === "accepted" && b.ride_finished && !b.already_rated ? `
          <label for="score-${b.id}">Rate this rider</label>
          <select id="score-${b.id}"><option>5</option><option>4</option><option>3</option><option>2</option><option>1</option></select>
          <button onclick="rate(${b.id})">Send rating</button>` : ""}
      </div>`).join("");
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

async function answer(bookingId, action) {
  try {
    await api(`/api/bookings/${bookingId}/${action}`, "POST");
    showMessage("message", action === "accept" ? "Request accepted." : "Request declined.");
    loadRequests();
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

async function rate(bookingId) {
  const score = parseInt(document.getElementById("score-" + bookingId).value, 10);
  try {
    await api("/api/ratings", "POST", { booking_id: bookingId, score: score });
    showMessage("message", "Thank you for rating.");
    loadRequests();
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

start();
