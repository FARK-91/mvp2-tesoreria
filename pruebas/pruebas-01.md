# Plan de Pruebas — Historia 01

**Historia:** [historia-01](../historia/historia-01.md) · **Estado:** ✅ Completado — 14/14 verde (2026-12-30)

> **Regla `/pair`:** Esta lista es la especificación. No se escribe código ni pruebas hasta aprobarla. Cada paso sigue el ciclo: prueba (rojo) → código mínimo → verde.

---

## Lista de pruebas

### A. Contrato Gate 0 (`treasury-contracts`)
1. `compute_dedup_hash devuelve el mismo hash ante entradas idénticas y distinto ante referencias o montos diferentes` — **Unitario (función pura `hashing.py`)** · Estado: 🟢 verde
2. `BankMovementContract valida NUMERIC(18,2), moneda, cuenta, erp_statement_line_id y convención de signos (cargo negativo / abono positivo)` — **Unitario (modelo Pydantic `models.py`)** · Estado: 🟢 verde
3. `El DDL ingestion_v1.sql crea las tablas de movimientos y documentos .md con pgvector sin errores en PostgreSQL` — **Integración (DB local)** · Estado: 🟢 verde

### B. Backend — Autenticación y Movimientos Pendientes (`FastAPI`)
4. `POST /auth/login con credenciales válidas devuelve sesión válida (200)` — **Endpoint** · Estado: 🟢 verde
5. `POST /auth/login con credenciales inválidas rechaza el acceso con error (401)` — **Endpoint** · Estado: 🟢 verde
6. `GET /movements sin sesión iniciada devuelve 401 y no expone movimientos` — **Endpoint** · Estado: 🟢 verde
7. `GET /movements con sesión válida devuelve solo movimientos pendientes con fecha, cuenta, referencia, concepto, monto exacto (al céntimo, con signo) y moneda` — **Endpoint** · Estado: 🟢 verde
8. `El usuario de BD de la Webapp (svc_webapp) solo tiene permiso SELECT sobre el esquema ingestion` — **Integración (DB local)** · Estado: 🟢 verde

### C. Frontend — Inicio de Sesión y Mesa de Conciliación (`React`)
9. `Un usuario sin sesión que intenta abrir la Mesa de Conciliación es redirigido a la pantalla de inicio de sesión` — **Componente / Ruta** · Estado: 🟢 verde
10. `El formulario de inicio de sesión con credenciales inválidas muestra un mensaje de error y no accede a la Mesa` — **Componente** · Estado: 🟢 verde
11. `La Mesa de Conciliación renderiza cada movimiento pendiente con fecha, cuenta, referencia, concepto, monto exacto con signo y moneda` — **Componente** · Estado: 🟢 verde

### D. Verificación manual
12. `Revisión visual de la pantalla de inicio de sesión y la tabla de la Mesa de Conciliación (legibilidad de montos, signos y moneda en español)` — **Manual** · Estado: 🟢 verde
13. `Docker Compose levanta PostgreSQL, aplica ingestion_v1.sql, ejecuta migraciones de reconciliation, carga el seed de Banesco y la app funciona punta a punta en local` — **Manual** · Estado: 🟢 verde
14. `Condición de cierre: PR en treasury-contracts revisado por Track A y etiquetado v1.0.0 antes del merge` — **Manual** · Estado: 🟢 verde (`https://github.com/FARK-91/treasury-contracts/releases/tag/v1.0.0`)

---

## Plan de implementación (orden de ejecución TDD)

1. **Contrato Gate 0:** crear la estructura de `treasury-contracts` (`CONTRACT-GATE0.md`, `sql/ingestion_v1.sql`, `models.py`, `hashing.py`) y pasar pruebas #1–#3.
2. **Base de datos y Docker local:** `docker-compose.yml` con PostgreSQL (`pgvector`), aplicar `ingestion_v1.sql`, rol `svc_webapp` (solo `SELECT` en `ingestion`), migraciones de `reconciliation` (`users`), *seed* de usuario analista (contraseña por env var) y *seed* de movimientos de Banesco. Validar prueba #8.
3. **Backend FastAPI:** endpoint `POST /auth/login` y `GET /movements` protegido (lectura de `ingestion` con exactitud `Decimal`/`NUMERIC(18,2)`). Pasar pruebas #4–#7.
4. **Frontend React:** pantalla de inicio de sesión, protección de ruta y Mesa de Conciliación con tabla de movimientos. Pasar pruebas #9–#11.
5. **Verificación final:** comprobar puntos manuales #12–#14 antes de sugerir `/code-review` y commit.

> **Nota de estado del repo:** actualmente no existe código de aplicación (`backend/`, `frontend/`, `docker-compose.yml`) ni el repo `treasury-contracts` local. Todo se creará desde cero en el orden indicado.
