# Historia 02

**Origen:** [backlog-02](../backlog/backlog-02.md) #1 · **Estado:** ✅ Aprobada (2026-12-30) · **Plan de pruebas:** [pruebas/pruebas-02.md](../pruebas/pruebas-02.md)

## Story
Como analista, quiero consultar las facturas, documentos fiscales y pagos registrados abiertos en el ERP desde la Webapp, para ubicarlos sin entrar al ERP.

## Acceptance criteria
- [ ] Dado un analista autenticado, cuando abre la vista de documentos fiscales abiertos en la Webapp, entonces ve las facturas y notas (crédito/débito) abiertas del ERP con su tipo, número, tercero, fecha, monto total, saldo pendiente exacto al céntimo y moneda.
- [ ] Dado un analista autenticado, cuando abre la vista de pagos registrados en la Webapp, entonces ve los pagos publicados pendientes de cruce bancario con su fecha, referencia, tercero, diario bancario, monto exacto al céntimo y moneda.
- [ ] Dado que no hay sesión iniciada o que el ERP no está disponible al consultar, cuando el usuario intenta ver documentos fiscales o pagos, entonces es redirigido al inicio de sesión si no está autenticado, o ve un aviso claro en español sin exponer credenciales ni detalles técnicos si falla la conexión con el ERP.

## Plan
- Definir los modelos canónicos de lectura (documentos fiscales, pagos registrados, terceros y diarios) y el puerto agnóstico al ERP junto con un adaptador simulado verificado mediante pruebas de contrato.
- Implementar el adaptador de lectura para Odoo v18 Staging (con credenciales y diario configurados por variables de entorno) para obtener facturas/notas abiertas y pagos publicados pendientes de cruce.
- Persistir la caché de lectura de documentos fiscales y pagos en el esquema propio de conciliación mediante una migración de base de datos.
- Exponer en el backend consultas protegidas por sesión para documentos fiscales abiertos y pagos pendientes, devolviendo montos exactos al céntimo y respuestas de error controladas si el ERP no responde.
- Incorporar en el frontend las vistas de documentos fiscales abiertos y pagos registrados protegidas por sesión, con manejo de mensajes de error en español.

## Out of scope
- Propuestas de conciliación, cálculo de puntaje o motor determinístico (Historia #2 de [backlog-02](../backlog/backlog-02.md)).
- Cualquier escritura, validación pre-commit o conciliación en Odoo (Historia #6 de [backlog-02](../backlog/backlog-02.md)).
- Búsqueda avanzada, filtros combinados, ordenamiento configurable y paginación.
- Sincronización en segundo plano programada o conexión en vivo con Track A (Gate 1).
- Roles diferenciados (Supervisor/Admin) y gestión de usuarios.

## Suggestions (your call)
- Extraer la validación de sesión Bearer a una dependencia compartida en el backend, ya que al agregar los endpoints de documentos fiscales y pagos la misma verificación que hoy existe en el listado de movimientos se repetirá en tres rutas.
