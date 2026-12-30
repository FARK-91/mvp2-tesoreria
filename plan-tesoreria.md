# Plan de Ejecución, Arquitectura y Gestión de Riesgos — Track B (MVP 2: Webapp y Agente de Conciliación Bancaria)

**Rol:** Project Management Técnico / Arquitectura de Solución  
**Fecha:** 2026-12-29  
**Modalidad:** Ejecución en paralelo (*Dual-Track*) con equipos dedicados e independientes para **Track A (MVP 1 — Ingesta)** y **Track B (MVP 2 — Webapp, Agente IA y Conciliación Transaccional)**.

---

## 1. Resumen Ejecutivo y Estrategia Dual-Track

El objetivo del **Track B (MVP 2)** es construir una Webapp operativa asistida por un Agente de IA conectado mediante API Token, orientada al área de tesorería. La plataforma permitirá consultar información financiera real, visualizar facturas, documentos fiscales y pagos registrados, recibir la alternativa más probable de conciliación para cada movimiento bancario procesado por el MVP 1 y **ejecutar la conciliación definitiva directamente en el ERP (Odoo v18.0 en este MVP)** previa aprobación explícita del usuario (*Human-in-the-Loop*).

La solución nace **agnóstica al ERP, escalable y parametrizable**, de modo que integrar futuros ERPs (SAP, NetSuite, Profit, Saint, Dynamics, etc.) requiera únicamente desarrollar un nuevo adaptador sin modificar el motor de conciliación, el agente de IA ni la interfaz web.

### Desacoplamiento entre Track A (MVP 1) y Track B (MVP 2)

Al contar con equipos separados, ambos frentes avanzan sin bloqueos mutuos bajo una estrategia **Contract-First**:

* **Track A (Productor — MVP 1):** Continúa su backlog de 13 historias (portales bancarios Banesco/Mercantil/Provincial, 2FA, multi-moneda `#9`, `pgvector` `#10` y deduplicación compuesta `#11`). No cambia su alcance ni se detiene.
* **Track B (Consumidor y Ejecutor — MVP 2):** Desarrolla la capa canónica, el conector ERP, el motor híbrido de conciliación, el agente IA y la Webapp utilizando *seeds* basados en los extractos reales ya validados (ej. los 251 movimientos de Banesco) y un entorno de **Odoo Staging** con diarios aislados.

### Puntos de Sincronización (*Integration Gates*)

| Gate | Momento | Objetivo y Entregable | Criterio de Aprobación |
|---|---|---|---|
| **Gate 0** | Semana 1 (Días 1–3) | Congelamiento del contrato compartido en PostgreSQL (`bank_movements`, `statement_documents`, `bank_accounts`), puente `erp_statement_line_id` y separación de esquemas (`ingestion.*` vs. `reconciliation.*`). | Contrato SQL/Pydantic versionado y aprobado por ambos líderes técnicos; diarios de Staging separados. |
| **Gate 1** | Al cerrar Historias `#9`, `#10` y `#11` en Track A | Conexión de flujo vivo: Track A inserta movimientos multi-moneda deduplicados y `.md` en `pgvector`; Track B apaga sus *seeds* de prueba. | Track B procesa movimientos reales insertados por Track A sin modificar lógica de negocio. |
| **Gate 2** | Semana 11 (Pre-UAT) | Integración del comando `trigger_bank_sync` de la Webapp con la cola real del worker de Track A y pruebas punta a punta. | Flujo completo validado en Staging: Ingesta → Propuesta IA → Aprobación HITL → Conciliación nativa en Odoo. |

---

## 2. Arquitectura y Contrato Transaccional Agnóstico al ERP (`ErpConnectorPort`)

El motor de conciliación, la Webapp y el Agente de IA **nunca interactúan con modelos ni APIs nativas de Odoo**. Toda operación pasa por una **Capa Canónica de Tesorería** y una interfaz de puerto única (`ErpConnectorPort`).

### 2.1 Modelo Canónico de Datos

| Entidad Canónica | Descripción | Mapeo en `OdooV18Adapter` | Escalabilidad Multi-ERP |
|---|---|---|---|
| `BankMovement` | Transacción bancaria del MVP 1 (fecha, monto, moneda, referencia, concepto, cuenta, `erp_statement_line_id`). | `account.bank.statement.line` + `account.journal`. | Mapeo a tabla/endpoint de movimientos bancarios del ERP destino. |
| `FiscalDocument` | Facturas de clientes/proveedores, notas de crédito/débito y documentos fiscales abiertos. | `account.move` (`out_invoice`, `in_invoice`, `out_refund`, `in_refund`) + `account.move.line`. | Conector REST/SOAP/ODBC hacia cuentas por cobrar y por pagar. |
| `RegisteredPayment` | Pagos de clientes y pagos a proveedores registrados en el ERP pendientes de cruce bancario. | `account.payment` (publicados, no conciliados). | Recibos de caja / órdenes de pago en tránsito. |
| `Counterparty` | Clientes y proveedores con identificación fiscal, cuentas asociadas y alias históricos. | `res.partner` + `res.partner.bank`. | Maestro de terceros normalizado por Tax ID / RIF / NIF. |
| `ReconciliationProposal` | Vínculo sugerido `1..N` con puntaje determinístico, justificación IA, estado y trazabilidad. | Propio de PostgreSQL (`reconciliation.*`). | 100% agnóstico al ERP. |

### 2.2 Contrato del Conector (`ErpConnectorPort`)

Todo adaptador de ERP debe implementar estrictamente los siguientes métodos y superar una suite automatizada de pruebas de contrato (validada inicialmente con `MockErpAdapter`):

**Operaciones de Lectura:**
1. `fetch_open_fiscal_documents(filters) -> list[FiscalDocument]`
2. `fetch_unreconciled_payments(filters) -> list[RegisteredPayment]`
3. `fetch_counterparties(updated_since) -> list[Counterparty]`
4. `fetch_bank_journals() -> list[BankJournal]`
5. `health_check() -> HealthStatus`

**Operaciones Transaccionales de Escritura:**
6. `validate_pre_commit(command: ReconciliationCommand) -> PreCommitResult`  
   Verifica en tiempo real contra el ERP que la línea bancaria y los documentos/pagos destino siguen abiertos y con el mismo saldo residual mostrado al usuario.
7. `execute_reconciliation(command: ReconciliationCommand, idempotency_key: str) -> ReconciliationReceipt`  
   Ejecuta la conciliación definitiva usando los métodos contables nativos del ERP (en `OdooV18Adapter`, cruce nativo de `account.move.line` respetando diarios, monedas, períodos cerrados y diferencial cambiario). Devuelve `erp_reconciliation_id`, fecha contable y montos aplicados.
8. `get_reconciliation_status(idempotency_key: str) -> ReconciliationReceipt | None`  
   Consulta si una transacción que sufrió *timeout* de red llegó a completarse antes de permitir reintentos.

### 2.3 Parametrización por Empresa y ERP

Configuración persistida en base de datos (sin despliegue de código):
* Ventana de días permitida entre fecha bancaria y fecha de documento/pago (ej. `-5` a `+15` días).
* Tolerancia de redondeo, comisiones simples y diferencial cambiario (vinculados a cuentas/modelos de ajuste autorizados en el ERP).
* Habilitación de cruces `1:N` y pagos parciales.
* Umbrales de confianza (ej. Alta `>= 85%`, Media `60–84%`, Baja `< 60%`).
* Techo opcional de monto para exigir doble aprobación (Analista + Supervisor).

---

## 3. Motor Híbrido de Conciliación y Agente IA

Manteniendo el principio validado en el MVP 1 (procesamiento determinístico local primero; IA solo donde aporta razonamiento), **el LLM nunca suma columnas ni calcula saldos**:

1. **Capa 1 — Pre-filtrado y Scoring Determinístico (SQL + Python):** Filtra por cuenta, dirección (cargo/abono), moneda/tasa cambiaria, ventana de fechas, referencia bancaria y tercero. Resuelve combinaciones exactas `1:1` y `1:N` (hasta 5 documentos del mismo tercero) y genera un **Top 3–5 de candidatos** con puntaje matemático explicable.
2. **Capa 2 — Desambiguación Semántica (`pgvector` + LLM vía API Token):** Interviene cuando no existe match determinístico exacto (descripciones abreviadas, cuentas de terceros, ambigüedad de conceptos). Recupera patrones aprobados en `pgvector`, evalúa el subconjunto reducido de candidatos y redacta una justificación clara y auditable para el analista.
3. **Capa 3 — Feedback Loop:** Cada aprobación, corrección o rechazo en la Webapp se guarda como ejemplo etiquetado en `pgvector` para mejorar la precisión de futuros ciclos.

---

## 4. Matriz de Escenarios Contables (Alcance MVP 2)

| Escenario de Conciliación | Comportamiento del Motor / Agente | Escritura Directa en ERP (MVP 2) |
|---|---|---|
| **1:1 contra Pago Registrado** (`BankMovement` ↔ `RegisteredPayment`) | Detecta coincidencia exacta de monto/moneda, ventana de fecha y referencia/tercero. | **Sí (Sprint 3).** Cruza la línea bancaria contra el pago en tránsito. |
| **1:1 contra Factura Abierta** (`BankMovement` ↔ `FiscalDocument`) | Propone cruce directo contra factura de cliente o proveedor indicando saldo resultante. | **Sí (Sprint 3).** Cancela total o parcialmente la factura. |
| **1:N Múltiples Facturas** (`1 BankMovement` ↔ `N FiscalDocuments` del mismo tercero) | El motor determinístico calcula la combinación exacta y el agente justifica la selección. | **Sí (Sprint 4).** Concilia el movimiento contra los apuntes aprobados. |
| **Diferencia dentro de tolerancia** (redondeo, comisión simple o diferencial cambiario) | Calcula la diferencia exacta y muestra la cuenta de ajuste parametrizada. | **Sí, condicionado (Sprint 4):** solo si existe cuenta/regla autorizada y está dentro del umbral. |
| **Casos complejos** (retenciones fiscales no emitidas en ERP, terceros no vinculados, diferencias fuera de tolerancia) | Presenta diagnóstico, candidatos y brecha exacta en la Mesa/Chat. | **No (Derivación controlada):** bloquea escritura directa y deriva a tratamiento contable manual en el ERP. |

---

## 5. Máquina de Estados y Flujo de Ejecución Segura (HITL)

Ninguna propuesta puede ejecutarse automáticamente sin aprobación explícita del usuario.

```text
[PROPOSED] ──(Usuario aprueba en UI)──► [APPROVED_LOCKED] ──(Pre-commit OK)──► [EXECUTING] ──► [RECONCILED]
    │                                          │                                    │
    ├─(Usuario rechaza)──► [REJECTED]          └─(Cambio en ERP)──► [STALE_CONFLICT] └─(Error/Timeout)──► [FAILED_REQUIRES_CHECK]
```

### Secuencia Operativa Paso a Paso

1. **Generación (`PROPOSED`):** El motor híbrido publica en la Mesa de Conciliación las alternativas ordenadas por probabilidad con su desglose numérico y explicación.
2. **Aprobación y Bloqueo (`APPROVED_LOCKED`):** El analista revisa (o ajusta manualmente la selección) y confirma. El backend adquiere un *lock* lógico sobre el movimiento y los documentos destino para impedir doble clic o concurrencia, generando una `idempotency_key` única.
3. **Validación en Vivo (`validate_pre_commit`):** Se consulta el ERP en tiempo real. Si el documento fue conciliado externamente o cambió su saldo, la propuesta pasa a `STALE_CONFLICT`, se libera el bloqueo y se informa al usuario sin escribir.
4. **Ejecución Transaccional (`EXECUTING` → `RECONCILED`):** El adaptador ejecuta `execute_reconciliation` dentro de la transacción atómica del ERP. Al recibir `ReconciliationReceipt`, se persiste `erp_reconciliation_id`, se cierra la partida y se alimenta `pgvector` con el aprendizaje.
5. **Recuperación ante Fallos (`FAILED_REQUIRES_CHECK`):** Ante error de negocio (ej. período cerrado), se expone el mensaje exacto del ERP. Ante *timeout* de red, se bloquean reintentos ciegos hasta validar `get_reconciliation_status`.

---

## 6. Controles Obligatorios de Seguridad y Auditoría Financiera

* **Human-in-the-Loop (HITL) Estricto:** Toda herramienta del agente con efecto de escritura (conciliación o disparo de sincronización bancaria) exige confirmación explícita en UI; el LLM no posee permisos para invocar `execute_reconciliation` directamente.
* **Cero Alucinaciones Numéricas:** Prohibido delegar aritmética al LLM. Toda cifra proviene de retornos estructurados (JSON/SQL/Python) con referencia al ID de extracto o documento del ERP.
* **Segregación de Credenciales y Principio de Mínimo Privilegio:** La cuenta técnica del ERP solo tiene permisos de lectura de tesorería y ejecución de conciliación (sin borrado ni edición de plan de cuentas). Secretos y API Tokens viven en variables de entorno/vault, nunca expuestos al contexto del LLM.
* **Trazabilidad en el ERP:** Cada asiento conciliado registra en su metadato/nota el usuario real de la Webapp que aprobó la operación y el ID de propuesta.
* **Bitácora Inmutable (*Append-Only*):** Registro obligatorio de: usuario aprobador, timestamp UTC, snapshot exacto de montos/documentos aprobados, puntaje determinístico, intervención del agente (si aplica), payload enviado al adaptador y `erp_reconciliation_id`.
* **Política de Reversión:** La Webapp no elimina asientos contables. Cualquier reversión se realiza desde el ERP bajo sus controles nativos y se refleja en la Webapp en el siguiente ciclo de sincronización.
* **Control de Cuota del API Token:** Límites de tokens por conversación/día, paginación estricta en respuestas de herramientas y truncamiento controlado de historial para prevenir errores `HTTP 429` y sobrecostos.

---

## 7. Plan de Ejecución y Base del Backlog — Track B (12 Semanas)

### Cronograma por Fases

| Fase / Sprint | Semanas | Enfoque Principal | Criterio de Salida (Quality Gate) |
|---|---|---|---|
| **Fase 0: Contrato y Cimientos** | Semanas 1–2 | Gate 0 con Track A, esquema PostgreSQL (`reconciliation.*`, `webapp.*`), `ErpConnectorPort`, `MockErpAdapter` y *seed* con datos reales de Banesco. | Pruebas de contrato en verde; 0 dependencias de Odoo en el dominio. |
| **Sprint 1: `OdooV18Adapter` (Lectura) + Motor Determinístico** | Semanas 3–4 | Sincronización de `FiscalDocument`, `RegisteredPayment`, `Counterparty` y diarios desde Odoo Staging. Motor de scoring `1:1` y tabla de parametrización. | 100% de exactitud aritmética en escenarios `1:1` sobre Odoo Staging. |
| **Sprint 2: Webapp Base + Agente IA (Read-Only)** | Semanas 5–6 | Backend FastAPI (SSE) + Frontend React (autenticación/roles, Chat con API Token, Mesa de Conciliación). Desambiguación semántica con `pgvector` y justificaciones. | Piloto interno *Read-Only*: analistas consultan datos reales y validan el Top 3 de propuestas. |
| **Sprint 3: Escritura Transaccional HITL (`1:1`)** | Semanas 7–8 | Máquina de estados, bloqueos de concurrencia, `validate_pre_commit`, `idempotency_key` y `execute_reconciliation` en `OdooV18Adapter` para pagos y facturas `1:1`. | Aprobación en Webapp genera conciliación nativa exacta en Odoo Staging y bloquea dobles ejecuciones. |
| **Sprint 4: Casos `1:N`, Tolerancias y Feedback Loop** | Semanas 9–10 | Cruces `1:N`, diferencial cambiario y comisiones dentro de tolerancia parametrizada, panel de auditoría inmutable y aprendizaje en `pgvector`. | Validación contable firmada sobre asientos `1:N` y diferencial cambiario en Staging. |
| **Cierre: Integración Gate 2, Hardening y UAT** | Semanas 11–12 | Conexión con worker real de Track A (`trigger_bank_sync`), pruebas de caos (*timeouts*, períodos cerrados, concurrencia, prompt injection), guía SDK multi-ERP y UAT. | 0 descuadres contables en 5 días hábiles de UAT controlado; bitácora al 100%. |

### Épicas Base para Desglose del Backlog (Track B)

1. **EP-01 — Arquitectura Canónica y Contrato Multi-ERP:** Esquema compartido PostgreSQL (Gate 0), migraciones aisladas, interfaz `ErpConnectorPort`, `MockErpAdapter` y pruebas de contrato TDD.
2. **EP-02 — Adaptador `OdooV18Adapter` (Lectura y Escritura Nativa):** Sincronización incremental de documentos fiscales, pagos y terceros; implementación de `validate_pre_commit`, `execute_reconciliation` y `get_reconciliation_status`.
3. **EP-03 — Motor Híbrido de Conciliación y Parametrización:** Reglas configurables por empresa/ERP, scoring determinístico (`1:1`, `1:N`, tolerancias), capa semántica `pgvector` + LLM y feedback loop.
4. **EP-04 — Backend API, Orquestador de Agente y Seguridad:** FastAPI con streaming SSE, conector LLM agnóstico por API Token, herramientas tipadas (*Tool Calling*), RBAC (Analista/Supervisor/Admin), límites de cuota y bitácora inmutable.
5. **EP-05 — Frontend Webapp (Mesa de Conciliación + Chat):** Interfaz React con tabla unificada de movimientos/documentos, tarjetas de propuesta con confianza y explicación, flujo de confirmación HITL, chat operativo y panel de auditoría.
6. **EP-06 — Máquina de Estados, Concurrencia y Resiliencia:** Bloqueos lógicos, manejo de `STALE_CONFLICT` y `FAILED_REQUIRES_CHECK`, idempotencia y pruebas de fallo controlado.
7. **EP-07 — Integración Dual-Track y Operación:** Integración con el worker del MVP 1 (`trigger_bank_sync` con *lock* por banco), carga manual asistida de PDF/TXT desde el chat y documentación para incorporar nuevos ERPs.

---

## 8. Gestión de Riesgos y Plan de Mitigación

| ID | Categoría | Riesgo | Prob. / Imp. | Estrategia de Mitigación |
|---|---|---|---|---|
| **R-01** | Dual-Track | **Deriva de contrato (*Schema Drift*)** entre Track A y Track B al avanzar en paralelo. | Media / Alta | Congelar contrato en Gate 0 usando paquete `shared_contracts` (Pydantic) + migraciones aisladas por esquema + pruebas automáticas de contrato en CI/Docker. |
| **R-02** | Dual-Track | **Colisión de datos en Odoo Staging** entre pruebas de ingesta (Track A) y conciliación (Track B). | Alta / Media | Asignar diarios bancarios y/o períodos contables exclusivos en Odoo Staging para cada equipo desde la Semana 1. |
| **R-03** | Contable | **Desincronización (*Stale Data*) o doble conciliación** por cambios concurrentes directos en el ERP. | Media / Crítica | Ejecutar `validate_pre_commit` en tiempo real antes de escribir, aplicar bloqueos lógicos en PostgreSQL y exigir `idempotency_key` en toda escritura. |
| **R-04** | Contable | **Descuadres por diferencias** (comisiones, retenciones fiscales o diferencial cambiario). | Alta / Crítica | Permitir escritura automática solo dentro de tolerancias con cuenta de ajuste parametrizada; derivar casos complejos (retenciones no emitidas) a flujo manual en ERP. |
| **R-05** | IA / Agente | **Alucinación numérica o Prompt Injection** que induzca a una conciliación errónea. | Media / Crítica | Cálculos 100% determinísticos en Python/SQL; el agente nunca ejecuta escritura directa sin confirmación HITL en UI con datos reales del backend. |
| **R-06** | Arquitectura | **Sobre-ingeniería multi-ERP** que retrase la entrega con Odoo v18.0. | Media / Media | Limitar `ErpConnectorPort` a los 8 métodos esenciales de tesorería y validar portabilidad exclusivamente con `MockErpAdapter` en TDD. |
| **R-07** | Operación | **Agotamiento de cuota (`HTTP 429`) o latencia alta** en el API Token del modelo LLM. | Media / Media | Invocar el LLM solo en casos ambiguos (Capa 2) y chat; aplicar límites de tokens, paginación en herramientas y modelo de respaldo configurable. |

---

## 9. KPIs del MVP Transaccional

* **Integridad Contable:** **0** asientos duplicados, corruptos o descuadrados en el ERP tras aprobaciones en la Webapp.
* **Exactitud Financiera del Agente:** **100%** de coincidencia exacta al céntimo entre las cifras mostradas en la Webapp/Chat y los registros reales en PostgreSQL/Odoo.
* **Precisión de Propuestas (Top-1 Accuracy):** `>= 80%` de las alternativas sugeridas como #1 aprobadas por el analista sin modificación manual al cierre del primer mes.
* **Eficiencia Operativa:** Reducción `>= 65%` en el tiempo diario invertido por tesorería en ubicar documentos fiscales, cruzar pagos y ejecutar la conciliación en Odoo.
* **Portabilidad Multi-ERP:** **0** líneas de código modificadas en el motor de conciliación, UI o agente al ejecutar la suite completa contra `MockErpAdapter`.
* **Gobierno y Trazabilidad:** **100%** de las conciliaciones ejecutadas con aprobación HITL registrada y vínculo verificable al `erp_reconciliation_id` en la bitácora de auditoría.