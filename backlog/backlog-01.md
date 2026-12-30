# Backlog 01 — Track B (MVP 2)

**Fecha:** 2026-12-29 · **Estado:** ✅ Aprobado · **Fuente:** [plan-tesoreria.md](../plan-tesoreria.md)

## Context
Webapp de tesorería asistida por un agente de IA que propone la conciliación más probable para cada movimiento bancario procesado por el MVP 1 y la ejecuta en Odoo v18 solo tras aprobación explícita (HITL), agnóstica al ERP. Para analistas y supervisores de tesorería.
Stack: Python + FastAPI (SSE), React, PostgreSQL + `pgvector`, Odoo v18 vía `ErpConnectorPort`, LLM vía API Token.
Expensive decisions: roles (Analista / Supervisor / Admin con doble aprobación por monto), multi-moneda (diferencial cambiario). No aplican: multi-empresa (una por despliegue), multi-idioma (solo español), offline.

## Backlog
1. Como analista, quiero entrar a la Webapp y ver los movimientos bancarios pendientes de conciliar, para saber qué tengo por cruzar.
2. Como analista, quiero consultar las facturas, documentos fiscales y pagos registrados abiertos en Odoo, para ubicarlos sin entrar al ERP. Requires: #1
3. Como analista, quiero ver para cada movimiento los 3–5 candidatos 1:1 más probables con su puntaje y desglose numérico, para decidir rápido. Requires: #2
4. Como analista, quiero una justificación en lenguaje claro cuando no hay coincidencia exacta, para entender propuestas ambiguas. Requires: #3
5. Como analista, quiero consultar por chat movimientos, facturas y pagos con cifras reales, para resolver dudas sin navegar pantallas. Requires: #2
6. Como administrador, quiero configurar la ventana de fechas, tolerancias, umbrales de confianza y el monto que exige doble aprobación sin desplegar código, para adaptar el motor. Requires: #3
7. Como analista, quiero aprobar una propuesta 1:1 (pago o factura) y que quede conciliada en Odoo, con aviso si algo cambió en el ERP, para cerrar la partida sin entrar al ERP. Requires: #3
8. Como analista, quiero ajustar la selección o rechazar una propuesta antes de aprobarla, para corregir sugerencias incorrectas. Requires: #3
9. Como analista, quiero saber cuándo una conciliación falló o quedó en duda (período cerrado, timeout) sin poder reintentarla a ciegas, para evitar asientos duplicados. Requires: #7
10. Como analista, quiero conciliar un movimiento contra varias facturas del mismo tercero (1:N), para cubrir pagos agrupados. Requires: #7
11. Como analista, quiero conciliar movimientos con diferencias dentro de tolerancia (redondeo, comisión, diferencial cambiario) usando la cuenta de ajuste autorizada, y que lo que esté fuera de tolerancia se derive a tratamiento manual, para no descuadrar. Requires: #6, #7
12. Como supervisor, quiero dar segunda aprobación a las conciliaciones que superan el monto definido, para controlar operaciones grandes. Requires: #6, #7
13. Como supervisor, quiero un panel de auditoría con quién aprobó qué, cuándo, montos e ID de conciliación en Odoo, para tener trazabilidad. Requires: #7
14. Como analista, quiero que mis aprobaciones, correcciones y rechazos mejoren las próximas propuestas, para que el agente acierte cada vez más. Requires: #4, #8
15. Como analista, quiero lanzar la sincronización bancaria y cargar un extracto PDF/TXT desde el chat, con confirmación, para traer movimientos nuevos sin esperar. Requires: #5
