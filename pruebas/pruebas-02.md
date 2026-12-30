# Plan de Pruebas — Historia 02

**Historia:** [historia-02](../historia/historia-02.md) · **Estado:** ✅ Aprobado (2026-12-30)

> **Regla `/pair`:** Esta lista es la especificación. No se escribe código ni pruebas hasta aprobarla. Cada paso sigue el ciclo: prueba (rojo) → código mínimo → verde.

---

## Lista de pruebas

### A. Puerto ERP y Modelos Canónicos (`ErpConnectorPort` + `MockErpAdapter`)
1. `Los modelos canónicos ErpFiscalDocument y ErpPayment validan NUMERIC(18,2), moneda en mayúsculas y campos obligatorios` — **Unitario (modelos Pydantic `erp/models.py`)** · Estado: 🟢 verde
2. `MockErpAdapter cumple el contrato de ErpConnectorPort devolviendo documentos fiscales abiertos y pagos publicados pendientes` — **Contrato (`ErpConnectorPort`)** · Estado: 🟢 verde

### B. Adaptador Odoo v18 y Caché en `reconciliation`
3. `OdooV18Adapter traduce facturas/notas abiertas y pagos publicados del ERP al modelo canónico filtrando por diario y usando credenciales desde variables de entorno` — **Unitario (adaptador con cliente RPC simulado)** · Estado: 🟢 verde
4. `OdooV18Adapter lanza ErpUnavailableError sin exponer credenciales ni detalles técnicos cuando Odoo no responde` — **Unitario (adaptador)** · Estado: 🟢 verde
5. `La migración 002_erp_cache.sql crea las tablas de caché de documentos fiscales y pagos en reconciliation con permisos para svc_webapp` — **Integración (DB local)** · Estado: 🟢 verde

### C. Backend — Endpoints Protegidos (`FastAPI`)
6. `GET /erp/documents sin sesión iniciada devuelve 401 y no expone documentos` — **Endpoint** · Estado: 🟢 verde
7. `GET /erp/documents con sesión válida devuelve facturas y notas abiertas con tipo, número, tercero, fecha, monto total, saldo pendiente exacto al céntimo y moneda` — **Endpoint** · Estado: 🟢 verde
8. `GET /erp/payments sin sesión iniciada devuelve 401 y no expone pagos` — **Endpoint** · Estado: 🟢 verde
9. `GET /erp/payments con sesión válida devuelve pagos publicados pendientes con fecha, referencia, tercero, diario bancario, monto exacto al céntimo y moneda` — **Endpoint** · Estado: 🟢 verde
10. `GET /erp/documents y GET /erp/payments devuelven 503 con aviso claro en español sin credenciales ni detalles técnicos cuando el ERP no está disponible` — **Endpoint** · Estado: 🟢 verde

### D. Frontend — Vistas de Documentos Fiscales y Pagos (`React` / JS)
11. `Un usuario sin sesión que intenta abrir /documentos o /pagos es redirigido a inicio de sesión sin exponer datos` — **Componente / Ruta** · Estado: 🟢 verde
12. `La vista de documentos fiscales renderiza tipo, número, tercero, fecha, monto total, saldo pendiente exacto al céntimo y moneda (escapando HTML)` — **Componente** · Estado: 🟢 verde
13. `La vista de pagos registrados renderiza fecha, referencia, tercero, diario bancario, monto exacto al céntimo y moneda (escapando HTML)` — **Componente** · Estado: ⚪ pendiente
14. `Cuando el ERP falla (503), las vistas de documentos y pagos muestran un aviso claro en español sin detalles técnicos` — **Componente** · Estado: ⚪ pendiente

### E. Verificación manual
15. `Revisión visual de las vistas de documentos fiscales abiertos y pagos registrados en español (legibilidad de montos, saldos y avisos de error)` — **Manual** · Estado: ⚪ pendiente
16. `Prueba de lectura real contra Odoo v18 Staging (con credenciales y diario en variables de entorno) y persistencia en caché reconciliation` — **Manual** · Estado: ⚪ pendiente

---

## Plan de implementación (orden de ejecución TDD)

1. **Puerto y modelos canónicos:** crear `backend/app/erp/models.py` (Pydantic puros), `backend/app/erp/port.py` (`ErpConnectorPort` + `ErpUnavailableError`) y `backend/app/erp/mock_adapter.py` (`MockErpAdapter`). Pasar pruebas #1–#2.
2. **Adaptador Odoo v18 + caché en BD:** crear `backend/app/erp/odoo_v18_adapter.py` (solo lectura vía XML-RPC con credenciales/diario desde env vars) y `backend/sql/002_erp_cache.sql` en `reconciliation`. Pasar pruebas #3–#5.
3. **Backend FastAPI:** exponer `GET /erp/documents` y `GET /erp/payments` protegidos por sesión, consumiendo `ErpConnectorPort` (con caché en `reconciliation` cuando `DATABASE_URL` está configurada) y manejando `ErpUnavailableError` como `503` seguro en español. Pasar pruebas #6–#10.
4. **Frontend:** extender `frontend/src/App.js` con protección de rutas `/documentos` y `/pagos`, consultas al backend con manejo de error `503` en español y renderizado seguro (`escapeHtml`) de tablas de documentos fiscales y pagos. Pasar pruebas #11–#14.
5. **Verificación final:** completar manuales #15–#16 (incluyendo prueba real contra Odoo v18 Staging cuando se confirme el diario) antes de sugerir `/code-review` y commit.

> **Nota sobre refactor sugerido en `historia-02.md`:** una vez en verde, podemos extraer la validación Bearer a una dependencia compartida de FastAPI en un paso de refactor separado (tú decides).
