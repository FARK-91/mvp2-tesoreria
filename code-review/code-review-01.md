# Code Review — Historia 01

**Historia:** [historia-01](../historia/historia-01.md) · **Plan de pruebas:** [pruebas-01](../pruebas/pruebas-01.md) · **Última revisión:** 2026-12-30 · **Recomendación:** 🟢 **Ready to commit**

---

## Blocker

Ninguno. Todos los blockers previos quedaron resueltos:

- ~~Login permite contraseña vacía si falta `ANALYST_PASSWORD`~~ — Resuelto en [backend/app/main.py](../backend/app/main.py#L51-L75) (`if not password` y `if not expected_pass`).
- ~~Interpolación HTML sin escapar (riesgo de XSS)~~ — Resuelto en [frontend/src/App.js](../frontend/src/App.js#L28-L44) con `escapeHtml`.
- ~~Backend lee movimientos y usuarios solo en memoria~~ — Resuelto en [backend/app/main.py](../backend/app/main.py#L51-L111): cuando `DATABASE_URL` está definida, `_verify_credentials` consulta `reconciliation.users` y `_load_pending_movements` consulta `ingestion.bank_movements` (`SELECT`, `WHERE status = 'pending'`), con `psycopg[binary]>=3.2` en [backend/requirements.txt](../backend/requirements.txt).

---

## Suggestion

- **Hash de contraseñas sin salt:** en [backend/app/main.py](../backend/app/main.py#L67-L68) se usa `hashlib.sha256` plano contra `reconciliation.users.password_hash`. Antes de salir a producción conviene migrar a `scrypt`, `argon2` o `bcrypt`.
- **Sesiones en memoria:** `SESSIONS` sigue siendo un `set` en proceso; aceptable para la Historia 01, pero conviene persistirlo (BD/Redis) antes de escalar a múltiples workers.
- **Contraseña de `svc_webapp` fija en SQL:** en [backend/sql/001_roles_and_reconciliation.sql](../backend/sql/001_roles_and_reconciliation.sql#L4) sigue `'svc_webapp_dev'`. Parametrizarla por variable de entorno antes de salir de desarrollo local.
- **Capa React mínima:** [frontend/src/App.js](../frontend/src/App.js) contiene solo funciones puras sin entry point/componentes React ni script de build en [frontend/package.json](../frontend/package.json).

---

## Looks good

- Consultas SQL parametrizadas (`%s`) en `_verify_credentials` y solo lectura (`SELECT`) sobre `ingestion.bank_movements`.
- Manejo exacto de montos con `Decimal` formateado a `.2f` y `currency.strip().upper()`.
- Contrato Gate 0 (`treasury-contracts` `v1.0.0`) fijado en [backend/requirements.txt](../backend/requirements.txt).
- Migración de `reconciliation.users` creada con `id`, `username`, `password_hash`, `role` y permisos para `svc_webapp`.
- Regla de Puertos Puros cumplida (sin imports prohibidos en módulos core).
- Pruebas frontend (`3/3`) y `treasury-contracts` unit tests (`5/5`) en verde.
