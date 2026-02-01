const form = document.querySelector("#add-form");
const statusEl = document.querySelector("#form-status");
const tableBody = document.querySelector("tbody");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusEl.textContent = "Saving…";
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());
  payload.quantity = Number(payload.quantity);

  const res = await fetch("/api/items", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (res.ok) {
    statusEl.textContent = "Saved!";
    form.reset();
    await refreshTable();
    setTimeout(() => (statusEl.textContent = ""), 1500);
  } else {
    const error = await res.json().catch(() => ({}));
    statusEl.textContent = error.error || "Error saving data";
  }
});

async function refreshTable() {
  const res = await fetch("/api/items");
  if (!res.ok) return;
  const items = await res.json();

  tableBody.innerHTML = "";
  if (!items.length) {
    tableBody.innerHTML = `<tr><td colspan="2" class="muted">No data yet.</td></tr>`;
    return;
  }

  for (const item of items) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${item.name}</td>
      <td>${item.quantity}</td>
    `;
    tableBody.appendChild(tr);
  }
}

refreshTable();
