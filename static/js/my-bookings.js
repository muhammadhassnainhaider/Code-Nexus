// My bookings page: cancel a booking and rate the driver (FR11, FR13). Owner: Hanzla.

async function start() {
  await setupPage();
  loadBookings();
}

async function loadBookings() {
  const bookings = await api("/api/bookings/mine");
  const box = document.getElementById("bookings");
  if (bookings.length === 0) {
    box.innerHTML = '<p class="muted">No bookings yet. <a href="/static/search.html">Find a ride</a>.</p>';
    return;
  }
  box.innerHTML = bookings.map((b) => `
    <div class="card">
      <b>${esc(b.origin)} → ${esc(b.destination)}</b> <span class="badge ${b.status}">${b.status}</span><br>
      ${esc(b.departure_time)} · ${b.seats} seat(s) · Rs ${b.price} per seat · driver ${esc(b.driver_name)}<br>
      ${["pending", "accepted"].includes(b.status) && !b.ride_finished
        ? `<button class="red" onclick="cancelBooking(${b.id})">Cancel booking</button>` : ""}
      ${b.status === "accepted" && b.ride_finished && !b.already_rated ? `
        <label for="score-${b.id}">Rate the driver</label>
        <select id="score-${b.id}"><option>5</option><option>4</option><option>3</option><option>2</option><option>1</option></select>
        <label for="comment-${b.id}">Comment (optional)</label>
        <input id="comment-${b.id}" maxlength="300">
        <button onclick="rate(${b.id})">Send rating</button>` : ""}
      ${b.already_rated ? '<p class="muted">You rated this ride. Thank you!</p>' : ""}
    </div>`).join("");
}

async function cancelBooking(id) {
  if (!confirm("Cancel this booking?")) return;
  try {
    await api(`/api/bookings/${id}/cancel`, "POST");
    showMessage("message", "Booking cancelled.");
    loadBookings();
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

async function rate(id) {
  try {
    await api("/api/ratings", "POST", {
      booking_id: id,
      score: parseInt(document.getElementById("score-" + id).value, 10),
      comment: document.getElementById("comment-" + id).value,
    });
    showMessage("message", "Thank you for rating.");
    loadBookings();
  } catch (error) {
    showMessage("message", error.message, true);
  }
}

start();
