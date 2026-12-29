async function api(url, method = "GET", body = null) {
  const options = { method: method, headers: {} };
  if (body !== null) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Something went wrong");
  }
  return data;
}

function showMessage(elementId, text, isError = false) {
  const box = document.getElementById(elementId);
  box.textContent = text;
  box.className = "message " + (isError ? "error" : "ok");
}

function esc(text) {
  const div = document.createElement("div");
  div.textContent = text === null || text === undefined ? "" : String(text);
  return div.innerHTML;
}

async function setupPage() {
  let user;
  try {
    user = await api("/api/me");
  } catch (error) {
    window.location.href = "/";
    return null;
  }
  const links = [
    ["search.html", "Find a ride"],
    ["my-bookings.html", "My bookings"],
    ["my-rides.html", "My rides"],
    ["driver.html", "Become a driver"],
    ["safety.html", "Safety"],
    ["notifications.html", "Notifications"],
  ];
  if (user.role === "admin") links.push(["admin.html", "Admin"]);
  const here = window.location.pathname.split("/").pop();
  let html = '<span class="brand">CarPool</span>';
  for (const [page, text] of links) {
    html += `<a href="/static/${page}" class="${page === here ? "active" : ""}">${text}</a>`;
  }
  html += `<a href="#" class="right" id="logout">Log out (${esc(user.name)})</a>`;
  document.querySelector("nav").innerHTML = html;
  document.getElementById("logout").onclick = async () => {
    await api("/api/logout", "POST");
    window.location.href = "/";
  };
  return user;
}
