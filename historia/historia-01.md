# Historia 01

**Origen:** [backlog-01](../backlog/backlog-01.md) #1 · **Estado:** ✅ Completada (2026-12-30) · **Plan de pruebas:** [pruebas/pruebas-01.md](../pruebas/pruebas-01.md) · **Referencia:** [validacion-gate-0.md](../validacion-gate-0.md)

## Story
Como analista, quiero entrar a la Webapp y ver los movimientos bancarios pendientes de conciliar, para saber qué tengo por cruzar.

## Acceptance criteria
- [x] Dado un analista registrado, cuando ingresa usuario y contraseña válidos, entonces accede a la Mesa de Conciliación; si son inválidos, ve un mensaje de error y no accede.
- [x] Dado que existen movimientos bancarios pendientes de conciliar, cuando el analista abre la Mesa de Conciliación, entonces ve cada movimiento con fecha, cuenta, referencia, concepto, monto con su signo (cargo/abono según la convención del contrato) y moneda, con las cifras exactas registradas (al céntimo, sin redondeos).
- [x] Dado un usuario sin sesión iniciada, cuando intenta abrir la Mesa de Conciliación, entonces es enviado a la pantalla de inicio de sesión y no ve ningún movimiento.

## Plan
- Contrato Gate 0: PR en `treasury-contracts` con `CONTRACT-GATE0.md`, DDL `ingestion_v1.sql`, modelos Pydantic y `compute_dedup_hash()`, incluyendo los 5 elementos obligatorios (`erp_statement_line_id`; `bank_account_number` + `currency`; tabla de documentos `.md` con columna `pgvector` y modelo/dimensión propuestos; `dedup_hash`; `NUMERIC(18,2)` + convención de signos).
- Revisión técnica con Track A (30–45 min) y etiqueta `v1.0.0`; la Webapp fija esa versión como dependencia.
- Datos locales: Docker Compose aplica el DDL del esquema `ingestion` y carga el *seed* de Banesco con `dedup_hash` calculado por la función del contrato.
- Esquema `reconciliation` con migraciones propias y un único usuario analista (contraseña en variable de entorno).
- Backend: inicio de sesión y consulta protegida de movimientos pendientes (lectura de `ingestion`, solo `SELECT`); Frontend: pantalla de inicio de sesión y Mesa de Conciliación con la tabla.

## Condición de cierre
- PR del contrato aprobado por Track A y etiquetado `v1.0.0` antes del merge de esta historia.

## Out of scope
- Roles y permisos diferenciados (Supervisor/Admin) y gestión de usuarios (alta, baja, recuperación de contraseña).
- Documentos fiscales, pagos, propuestas de conciliación y cualquier conexión con Odoo.
- Reserva del diario de Odoo Staging (acción del equipo; se necesita en #2 y #7).
- Filtros, búsqueda, ordenamiento configurable y paginación.
- Conexión en vivo con Track A (Gate 1) y sincronización bancaria.

## Suggestions (your call)
- Ninguna por ahora: no hay código existente que muestre patrones repetidos.
