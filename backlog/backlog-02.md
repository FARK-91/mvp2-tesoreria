# Backlog 02 — Track B (MVP 2)

**Fecha:** 2026-12-30 · **Estado:** ✅ Aprobado · **Fuente:** [plan-tesoreria.md](../plan-tesoreria.md) · **Continuación de:** [backlog-01.md](backlog-01.md) (tras cierre de [historia-01.md](../historia/historia-01.md))

## Context
Webapp de tesorería asistida por un agente de IA que propone la conciliación más probable para cada movimiento bancario del MVP 1 y la ejecuta en Odoo v18 solo tras aprobación explícita (HITL), agnóstica al ERP. Para analistas, supervisores y administradores de tesorería (continuación tras completar Historia 01: login y movimientos pendientes).
Stack: Python + FastAPI (SSE), React, PostgreSQL + `pgvector`, Odoo v18 vía `ErpConnectorPort`, LLM agnóstico vía API Token, Docker + CI.
Expensive decisions: roles (Analista / Supervisor / Admin con doble aprobación por monto), multi-moneda (diferencial cambiario). No aplican: multi-empresa (una por despliegue), multi-idioma (solo español), offline.

## Backlog
1. Como analista, quiero consultar las facturas, documentos fiscales y pagos registrados abiertos en el ERP desde la Webapp, para ubicarlos sin entrar al ERP.
2. Como analista, quiero ver para cada movimiento bancario los 3–5 candidatos 1:1 más probables con su puntaje y desglose numérico, para decidir rápido. Requires: #1
3. Como administrador, quiero configurar la ventana de fechas, tolerancias, umbrales de confianza y el monto que exige doble aprobación sin desplegar código, para adaptar el motor a la operación. Requires: #2
4. Como analista, quiero ver una justificación en lenguaje claro cuando no hay coincidencia exacta, para entender las propuestas ambiguas. Requires: #2
5. Como analista, quiero consultar por chat movimientos bancarios, facturas y pagos con cifras reales, para resolver dudas sin navegar pantallas. Requires: #1
6. Como analista, quiero aprobar una propuesta 1:1 (pago o factura) y que quede conciliada en el ERP, con aviso si algo cambió en el ERP, para cerrar la partida sin entrar al ERP. Requires: #2
7. Como analista, quiero ajustar manualmente la selección o rechazar una propuesta antes de aprobarla, para corregir sugerencias incorrectas. Requires: #2
8. Como analista, quiero saber cuándo una conciliación falló o quedó en duda por período cerrado o timeout, sin poder reintentarla a ciegas, para evitar asientos duplicados. Requires: #6
9. Como analista, quiero conciliar un movimiento bancario contra varias facturas abiertas del mismo tercero (1:N), para cubrir pagos agrupados. Requires: #6
10. Como analista, quiero conciliar movimientos con diferencias dentro de tolerancia (redondeo, comisión o diferencial cambiario) usando la cuenta de ajuste autorizada, y que lo fuera de tolerancia se derive a tratamiento manual, para evitar descuadres. Requires: #3, #6
11. Como supervisor, quiero dar segunda aprobación a las conciliaciones que superan el monto configurado, para controlar operaciones de alto impacto. Requires: #3, #6
12. Como supervisor, quiero consultar un panel de auditoría con quién aprobó qué, cuándo, los montos exactos y el ID de conciliación en el ERP, para tener trazabilidad completa. Requires: #6
13. Como analista, quiero que mis aprobaciones, correcciones y rechazos mejoren las propuestas futuras, para que el agente acierte cada vez más. Requires: #4, #7
14. Como analista, quiero lanzar la sincronización bancaria y cargar un extracto PDF/TXT desde el chat con confirmación explícita, para traer movimientos nuevos sin esperar. Requires: #5
