# Estado
Objetivo: crear API de incidencias.
Completado:
- Infraestructura.
- Especificación aprobada: [spec.md](/workspaces/it-service-desk/specs/spec.md), [plan.md](/workspaces/it-service-desk/specs/plan.md), [tasks.md](/workspaces/it-service-desk/specs/tasks.md) (US-01 a US-03).
- Issues:
  - US-01 Alta: #6
  - US-02 Consulta: #7
  - US-03 Estado y auditoría: #8

Pendiente:
- Implementación (T-00 a T-09).
- Pruebas.

## P7 Contexto
- IDs: US-01 (#6), US-02 (#7), US-03 (#8); CA-01.1 a CA-01.6 para US-01; SEC-01 en la política de seguridad.
- Decisión: plan de US-01 según experimento A (brief, contrato, spec, security-policy, project-state), que cubre CA-01.1 a CA-01.6 e incluye controles SEC-01 (inyección SQL, sin PII, puerto local).
- Experimento B (spec, project-state) cubre CA-01.1 a CA-01.6 pero omite el test de inyección SQL, PII y puerto local; añade test de recorte y criterio de terminado.
- Detalle de experimentos: docs/experimentos-contexto.md.
- Pruebas: ninguna ejecutada todavía; tokens no disponibles en ninguno de los dos experimentos.
- Decisiones (spec §6): aceptadas — transiciones libres (incluida la identidad), recorte antes de validar longitud, `description` y `created_at` en la respuesta, CA-03.5 se prueba con US-01.

Próximo paso: sección 06, MCP.

## Plan de traspasos
Estado: tareas planificadas, no realizadas. No hay código implementado ni pruebas ejecutadas para estas historias.

Orden: US-01 → US-02 → US-03. Cada historia pasa por Planner → Developer → QA → Security, con aprobación de la persona entre roles.

- US-01 Alta (#6):
  - Planner: CA-01.1 a CA-01.6, reglas de validación y criterio de terminado.
  - Developer: `POST /tickets`, tabla `tickets`, validación previa a la base de datos y SQL parametrizado.
  - QA: pruebas de CA-01.1 a CA-01.6, incluidos los límites de 120/121 y 1000/1001 caracteres.
  - Security: SQL parametrizado, ausencia de PII y de trazas en errores. Revisar si el cuerpo por defecto de los `422` expone el valor rechazado.
- US-02 Consulta (#7):
  - Planner: CA-02.1 a CA-02.4 y cuerpo esperado de `GET /tickets/{id}`.
  - Developer: `GET /tickets` y `GET /tickets/{id}` con `404` y `422`.
  - QA: pruebas de CA-02.1 a CA-02.4, incluida la lista vacía.
  - Security: validación de `id` entero, consultas parametrizadas y `404` sin detalles internos.
- US-03 Estado y auditoría (#8):
  - Planner: CA-03.1 a CA-03.6, regla de transiciones y atomicidad.
  - Developer: `PATCH /tickets/{id}/status`, tabla `audit` y escritura en una sola transacción.
  - QA: pruebas de CA-03.1 a CA-03.4 y de fallo a mitad de transacción (no recogida en la spec).
  - Security: parametrización de `UPDATE` e `INSERT`, atomicidad y errores sin SQL.

Si Security encuentra problemas, Developer corrige el código y QA repite las pruebas de la CA afectada; si la causa es ambigua en la spec, Planner la actualiza y la persona la aprueba antes de volver a Developer.

Decisiones de spec §6: aceptadas (ver spec §6).
Pendiente: revisar `plan.md`, `tasks.md` y `docs/security-policy.md` para asignar T-00 a T-09.

## US-01 Implementación (#6)
- `POST /tickets` implementado en `app/main.py` (Pydantic, SQL parametrizado, SQLite en `app/db.py`; ruta por `TICKETS_DB_PATH`).
- El `422` no devuelve el valor rechazado (manejador propio).
- CA-01.6 se verifica contando filas en la base de datos, porque `GET /tickets` es US-02.
- Pruebas: `tests/test_create_ticket.py`, 9 tests pasan; `ruff check .` sin errores.
