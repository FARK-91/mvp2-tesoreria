# AGENTS.md — Track B (MVP 2): Webapp y Agente de Conciliación Bancaria

## Contexto
Webapp para el área de tesorería, asistida por un agente de IA, que propone la conciliación más probable para cada movimiento bancario procesado por el MVP 1 (Track A — Ingesta) y la ejecuta en el ERP solo tras aprobación explícita del usuario (Human-in-the-Loop). Usuarios: analistas y supervisores de tesorería.

Plan de referencia: [plan-tesoreria.md](plan-tesoreria.md). Historial de decisiones: [MEMORY.md](MEMORY.md).

## Stack
| Capa | Tecnología |
|---|---|
| Backend | Python + FastAPI (streaming SSE), Pydantic (`shared_contracts`) |
| Frontend | React |
| Base de datos | PostgreSQL + `pgvector`: esquema `ingestion` (de Track A, solo lectura para la Webapp) y `reconciliation` (propiedad de Track B) |
| Contrato compartido | Repo `treasury-contracts` (Pydantic + DDL `ingestion`), instalado por tag de Git |
| ERP | Odoo v18.0 (Staging) vía `ErpConnectorPort` / `OdooV18Adapter`; `MockErpAdapter` para pruebas de contrato |
| IA | LLM agnóstico vía API Token |
| Infra | Docker + CI con pruebas de contrato |

## Decisiones caras
- **Roles:** Analista / Supervisor / Admin, con doble aprobación sobre un monto configurable.
- **Multi-moneda:** sí (diferencial cambiario).
- **Multi-empresa:** no — una empresa por despliegue.
- **Idioma:** solo español en MVP 2.
- **Offline:** no aplica.

## Reglas del proyecto
- El dominio, la Webapp y el agente nunca usan modelos/APIs nativas de Odoo; todo pasa por `ErpConnectorPort`.
- El LLM nunca hace aritmética: toda cifra proviene de SQL/Python con referencia al ID de origen.
- Ninguna escritura en el ERP sin aprobación explícita en la UI; el LLM no puede invocar `execute_reconciliation`.
- Toda escritura usa `validate_pre_commit` + `idempotency_key`; ante timeout, consultar `get_reconciliation_status` antes de reintentar.
- Bitácora append-only; la Webapp nunca elimina asientos contables.
- Secretos y API Tokens en variables de entorno/vault, nunca en el contexto del LLM.
- El esquema `ingestion` es de Track A: la Webapp solo hace `SELECT` (`svc_webapp`). Todo lo de Track B (usuarios, propuestas, bitácora, caché ERP) vive en `reconciliation`, con migraciones propias.
- Control de cambios del contrato: tras `v1.0.0`, todo cambio al esquema `ingestion` va por PR en `treasury-contracts` con aprobación de Track A y PM (`v1.x.0` compatible, `v2.0.0` disruptivo coordinado).
- **Regla de Puertos Puros (preparación Core Protegido):** toda lógica de alto valor (*core*) vive desacoplada detrás de interfaces/puertos puros en Python que reciban y devuelvan **únicamente modelos Pydantic**, sin importar drivers de BD, sesiones SQL ni clientes ERP. En Track B, el Motor de Scoring (`1:1`, `1:N`, diferencial cambiario) y el Orquestador del Agente IA se implementan detrás de `ReconciliationCorePort` y `AgentCorePort`; el acceso a PostgreSQL/`pgvector` y `OdooV18Adapter` queda estrictamente fuera. En `/code-review`, ningún archivo en `core_parsing`, `core_reconciliation` o `core_agent` puede importar `psycopg`, `sqlalchemy`, `xmlrpc` ni `playwright`.

## Forma de trabajo
Skills en `.agents/skills/`: `/backlog` → `/story` → `/pair` → `/code-review`. El agente propone; el usuario decide y hace los commits.

## Artefactos y numeración (obligatorio)
Todo artefacto generado por las skills se guarda en su carpeta con número correlativo de 2 dígitos (`01`, `02`, …), sin reutilizar ni saltar números:

| Skill | Carpeta | Archivo | Contenido |
|---|---|---|---|
| `/backlog` | `backlog/` | `backlog-NN.md` | Contexto + lista de historias aprobadas. |
| `/story` | `historia/` | `historia-NN.md` | Historia, criterios, plan, fuera de alcance. Indica su origen (`backlog-NN` #ítem). |
| `/pair` | `pruebas/` | `pruebas-NN.md` | Lista de pruebas aprobada y su estado (rojo/verde/manual). `NN` = número de la historia que prueba. |
| `/code-review` | `code-review/` | `code-review-NN.md` | Revisión de código de la implementación correspondiente. `NN` = número de la historia revisada. |

- Antes de crear un archivo, revisar la carpeta y usar el siguiente número libre.
- Si una historia se divide, las nuevas reciben los siguientes números correlativos y se anotan en su `backlog-NN.md` de origen.
- Cada archivo enlaza a los relacionados (backlog ↔ historia ↔ pruebas ↔ code-review).
- Al crear o cambiar de estado un artefacto, registrarlo en el historial de [MEMORY.md](MEMORY.md).
