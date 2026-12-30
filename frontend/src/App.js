const PROTECTED_VIEWS = {
  "/mesa": "mesa",
  "/documentos": "documentos",
  "/pagos": "pagos",
};

export function resolveRoute({ path, sessionToken, movements = [] }) {
  if (PROTECTED_VIEWS[path] && !sessionToken) {
    return { view: "login", redirectTo: "/login", movements: [] };
  }
  return { view: PROTECTED_VIEWS[path] || "login", redirectTo: null, movements };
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

const DOC_TYPE_LABELS = {
  invoice: "Factura",
  credit_note: "Nota de crédito",
  debit_note: "Nota de débito",
};

export function renderFiscalDocumentsTable(documents = []) {
  const rows = documents
    .map(
      (d) =>
        `<tr><td>${escapeHtml(DOC_TYPE_LABELS[d.document_type] || d.document_type)}</td><td>${escapeHtml(d.number)}</td><td>${escapeHtml(d.partner_name)}</td><td>${escapeHtml(d.issue_date)}</td><td>${escapeHtml(d.total_amount)}</td><td>${escapeHtml(d.residual_amount)}</td><td>${escapeHtml(d.currency)}</td></tr>`
    )
    .join("");
  return `<table><thead><tr><th>Tipo</th><th>Número</th><th>Tercero</th><th>Fecha</th><th>Monto total</th><th>Saldo pendiente</th><th>Moneda</th></tr></thead><tbody>${rows}</tbody></table>`;
}
