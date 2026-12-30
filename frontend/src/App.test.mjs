import test from "node:test";
import assert from "node:assert/strict";

import { renderMovementsTable, resolveRoute, submitLogin } from "./App.js";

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
