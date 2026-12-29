// Login and registration page (FR1, FR2, FR3).

document.getElementById("login-form").onsubmit = async (event) => {
  event.preventDefault(); // stop the page from reloading
  try {
    await api("/api/login", "POST", {
      email: document.getElementById("login-email").value,
      password: document.getElementById("login-password").value,
    });
    window.location.href = "/static/search.html";
  } catch (error) {
    showMessage("login-message", error.message, true);
  }
};

document.getElementById("register-form").onsubmit = async (event) => {
  event.preventDefault();
  try {
    await api("/api/register", "POST", {
      name: document.getElementById("name").value,
      email: document.getElementById("email").value,
      phone: document.getElementById("phone").value,
      password: document.getElementById("password").value,
    });
    showMessage("register-message", "Account created. You can log in now.");
    document.getElementById("register-form").reset();
  } catch (error) {
    showMessage("register-message", error.message, true);
  }
};
