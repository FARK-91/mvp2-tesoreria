import test from "node:test";
import assert from "node:assert/strict";

import {
  renderFiscalDocumentsTable,
  renderMovementsTable,
  resolveRoute,
  submitLogin,
} from "./App.js";

test("usuario sin sesión que intenta abrir la Mesa de Conciliación es redirigido a inicio de sesión", () => {
  const result = resolveRoute({ path: "/mesa", sessionToken: null });
  assert.equal(result.view, "login");
  assert.equal(result.redirectTo, "/login");
  assert.equal(result.movements.length, 0);
});

test("formulario de inicio de sesión con credenciales inválidas muestra error y no accede a la Mesa", async () => {
  const fakeFetch = async () => ({
    ok: false,
    status: 401,
    json: async () => ({ detail: "Credenciales inválidas" }),
  });

  const result = await submitLogin({
    username: "analista",
    password: "incorrecta",
    fetchImpl: fakeFetch,
  });

  assert.equal(result.view, "login");
  assert.equal(result.sessionToken, null);
  assert.equal(result.error, "Credenciales inválidas");
});

test("Mesa de Conciliación renderiza cada movimiento pendiente con fecha, cuenta, referencia, concepto, monto exacto con signo y moneda", () => {
  const html = renderMovementsTable([
    {
      movement_date: "2026-12-01",
      bank_account_number: "0134-0001-01-0001234567",
      reference: "REF-100",
      description: "Abono cliente ABC",
      amount: "1500.75",
      currency: "VES",
      status: "pending",
    },
    {
      movement_date: "2026-12-02",
      bank_account_number: "0134-0001-01-0001234567",
      reference: "REF-101",
      description: "Pago proveedor XYZ",
      amount: "-250.00",
      currency: "USD",
      status: "pending",
    },
  ]);

  assert.match(html, /2026-12-01/);
  assert.match(html, /0134-0001-01-0001234567/);
  assert.match(html, /REF-100/);
  assert.match(html, /Abono cliente ABC/);
  assert.match(html, /1500\.75/);
  assert.match(html, /VES/);
  assert.match(html, /-250\.00/);
  assert.match(html, /USD/);
});

test("usuario sin sesión que intenta abrir /documentos o /pagos es redirigido a inicio de sesión sin exponer datos", () => {
  for (const path of ["/documentos", "/pagos"]) {
    const result = resolveRoute({ path, sessionToken: null });
    assert.equal(result.view, "login");
    assert.equal(result.redirectTo, "/login");
    assert.equal(result.movements.length, 0);
  }
});

test("vista de documentos fiscales renderiza los 7 campos exactos escapando HTML", () => {
  const html = renderFiscalDocumentsTable([
    {
      document_type: "invoice",
      number: "FAC-000123",
      partner_name: "Alfa <script>alert(1)</script>",
      issue_date: "2026-12-05",
      total_amount: "2500.50",
      residual_amount: "1250.25",
      currency: "VES",
    },
  ]);

  assert.match(html, /Factura/);
  assert.match(html, /FAC-000123/);
  assert.match(html, /Alfa &lt;script&gt;alert\(1\)&lt;\/script&gt;/);
  assert.doesNotMatch(html, /<script>/);
  assert.match(html, /2026-12-05/);
  assert.match(html, /2500\.50/);
  assert.match(html, /1250\.25/);
  assert.match(html, /VES/);
});
