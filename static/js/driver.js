
async function start() {
  const user = await setupPage();
  const status = document.getElementById("status");
  const texts = {
    none: "You are not a driver yet. Fill in the form below to apply.",
    pending: "Your application is waiting for an admin to check it.",
    approved: 'You are an approved driver. <a href="/static/my-rides.html">Offer a ride</a>.',
    rejected: "Your application was rejected: " + esc(user.rejection_reason) + ". Please fix it and apply again.",
  };
  status.innerHTML = "<b>Status:</b> " + texts[user.driver_status];
  if (user.driver_status === "pending" || user.driver_status === "approved") {
    document.getElementById("driver-form").style.display = "none";
  }
}

document.getElementById("driver-form").onsubmit = async (event) => {
  event.preventDefault();
  try {
    await api("/api/driver/apply", "POST", {
      licence_number: document.getElementById("licence").value,
      make: document.getElementById("make").value,
      model: document.getElementById("model").value,
      colour: document.getElementById("colour").value,
      plate: document.getElementById("plate").value,
      seats: parseInt(document.getElementById("seats").value, 10),
    });
    showMessage("message", "Application sent. An admin will check it soon.");
    start();
  } catch (error) {
    showMessage("message", error.message, true);
  }
};

start();
