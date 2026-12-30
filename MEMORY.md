# MEMORY — Avanza Motor

Registro histórico de decisiones y estado del trabajo.

---

## Estado actual

🟢 **Fase:** Track B (MVP 2 — Webapp + Agente de Conciliación Bancaria) · Backlog v2 (14 historias restantes, Sprint 1 → Cierre) **aprobado** 2026-12-30 → [backlog/backlog-02.md](backlog/backlog-02.md) (continuación de [backlog/backlog-01.md](backlog/backlog-01.md)). [historia/historia-01.md](historia/historia-01.md) **completada y commiteada** (`4dbdf89`, 2026-12-30). [historia/historia-02.md](historia/historia-02.md) **aprobada** 2026-12-30 (consulta de documentos fiscales y pagos abiertos del ERP). Siguiente paso: `/pair` sobre Historia 02 (`pruebas/pruebas-02.md`; pendiente de equipo: confirmar diario de Odoo Staging para #1 y #6). Fuente: [plan-tesoreria.md](plan-tesoreria.md).

---

## Registro de decisiones

### 2026-12-30 — Artefactos de `/code-review` en `code-review/`

**Contexto:** El usuario solicita mantener un registro persistente de cada revisión de código asociada a su implementación.

**Decisión:**
- Cada ejecución de `/code-review` se guarda en `code-review/code-review-NN.md`, donde `NN` corresponde al número de la historia revisada (ej. `code-review-01.md` para Historia 01).
- Registrado como regla obligatoria en [AGENTS.md](AGENTS.md) → "Artefactos y numeración".

---

### 2026-12-30 — Regla de Puertos Puros (Preparación Core Protegido)

**Contexto:** Reactivación de ambos frentes (Track A y Track B). Los dos MVPs actuales se desplegarán en servidores propios con Docker sin cambios de alcance, cronograma ni backlog. Tras culminarlos, la lógica *core* migrará a una arquitectura protegida contra plagio (Stateless Core API + Edge Ligero, ref. `plan-tesoreria-protegido.md`).

**Decisión:**
- **Regla obligatoria:** toda la lógica de alto valor (*core*) vive detrás de puertos puros en Python que reciban y devuelvan únicamente modelos Pydantic (sin drivers de BD, sesiones SQL ni clientes ERP).
- **Track B:** Motor de Scoring (`1:1`, `1:N`, diferencial cambiario) y Orquestador del Agente IA detrás de `ReconciliationCorePort` y `AgentCorePort`; acceso a PostgreSQL/`pgvector` y `OdooV18Adapter` estrictamente fuera.
- **Verificación en `/code-review`:** ningún archivo en `core_parsing`, `core_reconciliation` o `core_agent` puede importar `psycopg`, `sqlalchemy`, `xmlrpc` ni `playwright`.
- Registrado en [AGENTS.md](AGENTS.md). Se continúa con Historia #1 y PR `v1.0.0` en `treasury-contracts`.

---

### 2026-12-30 — Gobernanza del Gate 0 y esquemas de base de datos

**Contexto:** [validacion-gate-0.md](validacion-gate-0.md) (PM): Track A trabaja en otro repositorio y es el productor real de los datos; el contrato no puede definirse unilateralmente.

**Decisión:**
- El contrato se entrega dentro de la Historia #1 como PR en el repo `treasury-contracts`, revisado con Track A y etiquetado `v1.0.0` antes del merge (condición de cierre).
- Se elimina el esquema `webapp.*`: todo lo de Track B vive en `reconciliation`; `ingestion` es solo lectura para la Webapp.
- Cambios posteriores al contrato por PR con aprobación de Track A y PM (semver). Registrado en [AGENTS.md](AGENTS.md).
- Usuario único analista por *seed* en la Historia #1; gestión de usuarios fuera de alcance.
- Pendiente del equipo: confirmar el diario de Odoo Staging para #2 y #7.

---

### 2026-12-29 — Artefactos versionados con numeración correlativa

**Contexto:** El usuario pide orden y control del proyecto sobre lo que generan las skills.

**Decisión:**
- Backlogs en `backlog/backlog-NN.md`, historias en `historia/historia-NN.md`, planes de prueba de `/pair` en `pruebas/pruebas-NN.md` (NN = número de la historia).
- Numeración correlativa de 2 dígitos, sin reutilizar ni saltar números. Regla completa en [AGENTS.md](AGENTS.md) → "Artefactos y numeración".

---

### 2026-12-29 — Plan Track B (MVP 2) y backlog inicial

**Contexto:** Se ejecuta en paralelo (Dual-Track) con Track A (MVP 1 — Ingesta bancaria). Track B consume los movimientos de Track A y construye Webapp + Agente IA que proponen conciliaciones y las ejecutan en el ERP con aprobación humana (HITL). Contrato compartido en PostgreSQL congelado en Gate 0.

**Decisión:**
- Stack Track B (según plan):

| Capa | Tecnología |
|---|---|
| Backend | Python + FastAPI (streaming SSE), Pydantic (`shared_contracts`) |
| Frontend | React |
| Base de datos | PostgreSQL (esquemas `ingestion.*`, `reconciliation.*`, `webapp.*`) + `pgvector` |
| ERP | Odoo v18.0 (Staging) vía `ErpConnectorPort` / `OdooV18Adapter`; `MockErpAdapter` para pruebas de contrato |
| IA | LLM agnóstico vía API Token (solo desambiguación y chat; nunca aritmética) |
| Infra | Docker + CI con pruebas de contrato |

- Decisiones caras que aplican: roles (Analista / Supervisor / Admin, con doble aprobación por monto) y multi-moneda (diferencial cambiario). Offline: no aplica. Multi-empresa: **no** — una empresa por despliegue (confirmado 2026-12-29). Idioma: **solo español** en MVP 2 (confirmado 2026-12-29).
- Principios: HITL estricto, cero aritmética en el LLM, bitácora append-only, la Webapp nunca elimina asientos.

---

### 2026-11-18 — Desacoplamiento de Odoo y Base de Datos Local PostgreSQL

**Contexto:** 

**Decisión:**
- 

---

### 2026-11-09 — Definición del stack tecnológico

**Contexto:** 

**Opciones evaluadas:**
1. 

**Decisión:** 

**Stack definido:**
| Capa | Tecnología |
|---|---|


**Razones:**
- 

---

## Historial de trabajo

| Fecha | Acción | Estado |
|---|---|---|
| 2026-11-09 | (sin registrar) | — |
| 2026-12-29 | Lectura de `plan-tesoreria.md` y propuesta de backlog v1 Track B (15 historias) | ✅ Aprobado |
| 2026-12-29 | Creación de `AGENTS.md` con contexto, stack y reglas | ✅ Hecho |
| 2026-12-29 | Regla de artefactos numerados; creados `backlog/backlog-01.md` y `historia/historia-01.md` (pendiente `/story`) | ✅ Hecho |
| 2026-12-29 | `/story` sobre `historia/historia-01.md`: criterios y plan propuestos | ✅ Aprobado |
| 2026-12-30 | Historia 01 ajustada con `validacion-gate-0.md`; `AGENTS.md` actualizado (esquemas y control de cambios) | ✅ Aprobado |
| 2026-12-30 | `/pair` sobre Historia 01: plan de pruebas e implementación en `pruebas/pruebas-01.md` | ✅ Aprobado |
| 2026-12-30 | Registro de Regla de Puertos Puros (Core Protegido) en `AGENTS.md` y `MEMORY.md` | ✅ Hecho |
| 2026-12-30 | Contrato Gate 0 aprobado por Track A y publicado en `treasury-contracts` tag `v1.0.0` | ✅ Hecho |
| 2026-12-30 | Historia 01 completada: `pruebas/pruebas-01.md` 14/14 en verde (incluye `VM12` y `VM13` con `seed_banesco.sql`) | ✅ Completada |
| 2026-12-30 | `/pair` sobre Historia 02: plan de pruebas e implementación en `pruebas/pruebas-02.md` | ✅ Aprobado |
| 2026-12-30 | Regla de `/code-review` en `code-review/code-review-NN.md` agregada a `AGENTS.md` y `MEMORY.md`; creado `code-review/code-review-01.md` (Fix blockers first) | ✅ Hecho |
| 2026-12-30 | Actualizado `code-review/code-review-01.md`: 2 blockers resueltos (login vacío y XSS); pendiente conexión real a PostgreSQL en `backend/app/main.py` | 🟡 Fix blockers first |
| 2026-12-30 | Actualizado `code-review/code-review-01.md`: todos los blockers resueltos (`psycopg` + consultas a PostgreSQL en `main.py`) | ✅ Ready to commit |
| 2026-12-30 | Commit de Historia 01 en el repositorio (`4dbdf89` — Gate 0 `v1.0.0`, backend PostgreSQL, frontend y artefactos 01) | ✅ Commiteado |
| 2026-12-30 | Creado y aprobado `backlog/backlog-02.md` (14 historias restantes de MVP 2, Sprint 1 → Cierre) | ✅ Aprobado |
| 2026-12-30 | `/story` sobre `historia/historia-02.md` (origen: `backlog-02.md` #1): criterios y plan aprobados | ✅ Aprobado |

