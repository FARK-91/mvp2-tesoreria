export function resolveRoute({ path, sessionToken, movements = [] }) {
  if (path === "/mesa" && !sessionToken) {
    return { view: "login", redirectTo: "/login", movements: [] };
  }
  return { view: path === "/mesa" ? "mesa" : "login", redirectTo: null, movements };
}

export async function submitLogin({ username, password, fetchImpl = fetch }) {
  const response = await fetchImpl("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    return {
      view: "login",
      sessionToken: null,
      error: body.detail || "Credenciales inválidas",
    };
  }

  const data = await response.json();
  return { view: "mesa", sessionToken: data.access_token, error: null };
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function renderMovementsTable(movements = []) {
  const rows = movements
    .map(
      (m) =>
        `<tr><td>${escapeHtml(m.movement_date)}</td><td>${escapeHtml(m.bank_account_number)}</td><td>${escapeHtml(m.reference)}</td><td>${escapeHtml(m.description)}</td><td>${escapeHtml(m.amount)}</td><td>${escapeHtml(m.currency)}</td></tr>`
    )
    .join("");
  return `<table><thead><tr><th>Fecha</th><th>Cuenta</th><th>Referencia</th><th>Concepto</th><th>Monto</th><th>Moneda</th></tr></thead><tbody>${rows}</tbody></table>`;
}
