# Alineación Dual-Track y Contrato Gate 0 — Equipo Track B (MVP 2: Webapp y Agente IA)

**De:** Project Management  
**Para:** Equipo de Desarrollo — Track B (MVP 2)  
**Fecha:** 2026-12-30  
**Asunto:** Validación de enfoque vertical, gobernanza del Gate 0 y estructura del repositorio `treasury-contracts`

---

## 1. Validación de Enfoque y Regla de Gobernanza

Su planteamiento de mantener un **backlog estrictamente vertical** es correcto y queda aprobado: el Gate 0, el contrato con Track A, el conector a Odoo, el mock del ERP y la bitácora **no se abrirán como historias técnicas aisladas**, sino que se construirán *just-in-time* dentro de la primera historia que los necesite (el contrato y la lectura de movimientos en la Historia #1; la bitácora en la #7, etc.).

Sin embargo, dado que **Track A (MVP 1 — Ingesta)** trabaja en un repositorio separado y es el productor real de los datos bancarios y de `pgvector`, el contrato no puede quedar definido de forma unilateral. Para evitar *Schema Drift* y retrabajo en la integración, operaremos bajo el siguiente flujo:

1. **Track B redacta el borrador del contrato** como primer entregable técnico dentro de su **Historia #1**, abriendo un Pull Request en un repositorio compartido ultraliviano (`treasury-contracts`).
2. **Revisión técnica express con Track A (30–45 min):** Antes de cerrar la Historia #1, el referente técnico de Track A validará el PR contra la realidad de sus extractos (Banesco/Mercantil/Provincial) y `xmlrpc.client` de Odoo v18.0.
3. **Congelamiento `v1.0.0` (aprobación PM):** Una vez aprobado el PR, se etiqueta `v1.0.0`. Track B fija esa versión en sus dependencias, levanta sus datos *seed* en local y continúa todo su backlog sin depender del ritmo de Track A.

---

## 2. Repositorio Ultraliviano Propuesto: `treasury-contracts`

Para mantener desacoplados ambos repositorios (evitando arrastrar dependencias entre FastAPI y Playwright), el contrato compartido vivirá en un tercer repositorio mínimo instalable por tag de Git (`git+https://.../treasury-contracts.git@v1.0.0`):

```text
treasury-contracts/
├── CONTRACT-GATE0.md              # Reglas, diccionario de campos y control de cambios
├── sql/
│   └── ingestion_v1.sql           # DDL oficial de las tablas compartidas (esquema ingestion)
├── src/treasury_contracts/
│   ├── models.py                  # Contratos Pydantic (BankMovementContract, StatementDocContract)
│   └── hashing.py                 # Función pura determinística para compute_dedup_hash()
└── pyproject.toml                 # Empaquetado mínimo (solo Pydantic, 0 dependencias pesadas)
```

> **Nota sobre `hashing.py`:** Incluir la función pura `compute_dedup_hash()` en el contrato garantiza que Track A y Track B calculen exactamente el mismo identificador compuesto (necesario porque existen referencias repetidas en el mismo día, como pagos móviles y sus comisiones).

---

## 3. Propiedad de Base de Datos y Aislamiento en Staging

Al compartir la misma instancia de PostgreSQL (`pgvector`) en Staging y Producción desde repositorios distintos, aplicaremos separación estricta de esquemas y migraciones:

* **Esquema `ingestion` (Frontera compartida — Solo Lectura para Track B):** Propiedad de escritura de Track A (`alembic_version_ingestion`). En Staging/Prod el usuario de base de datos de la Webapp (`svc_webapp`) tendrá únicamente `SELECT` sobre este esquema. En su **Docker Compose local**, Track B aplicará `sql/ingestion_v1.sql` de `treasury-contracts` y cargará sus *seeds* de prueba.
* **Esquema `reconciliation` (Propiedad exclusiva de Track B):** Tablas `proposals`, `erp_documents_cache`, `erp_profiles`, `audit_log`, `users`, etc. Track B gestiona sus propias migraciones en su repositorio (`alembic_version_reconciliation`) con total autonomía.
* **Odoo Staging:** Utilizarán diarios bancarios exclusivos para pruebas de conciliación transaccional, separados de los diarios de prueba de ingesta de Track A.

---

## 4. Decisiones y Acciones Esperadas de Track B (Historia #1)

1. **Arrancar la Historia #1 de inmediato** abriendo el PR inicial en `treasury-contracts` con la propuesta de `CONTRACT-GATE0.md`, `sql/ingestion_v1.sql`, `models.py` y `hashing.py`.
2. **Asegurar que el borrador del contrato incluya los 5 elementos clave:**
   * `erp_statement_line_id` (puente obligatorio hacia `account.bank.statement.line` en Odoo para ejecutar la conciliación definitiva).
   * `bank_account_number` y `currency` (soporte multi-moneda y mapeo de diarios).
   * Tabla de documentos `.md` y columna de embeddings `pgvector` (especificando modelo/dimensión propuesta).
   * `dedup_hash` compuesto.
   * Tipos de datos numéricos exactos (`NUMERIC(18,2)`) y convención de signos.
3. **Agendar la revisión de 30 min con Track A** antes de hacer merge de la Historia #1 para cerrar y etiquetar `v1.0.0`.
4. **Confirmar el diario de Odoo Staging** que reservarán para las pruebas de lectura y escritura de `OdooV18Adapter`.
5. **Control de cambios posterior a `v1.0.0`:** Cualquier ajuste futuro al esquema `ingestion` deberá tramitarse vía PR en `treasury-contracts` con aprobación de Track A y PM (versionado semántico: `v1.x.0` compatible, `v2.0.0` disruptivo coordinado).