# Estado
Objetivo: crear API de incidencias.
- Completado: infraestructura y especificación aprobada ([spec.md](/workspaces/it-service-desk/specs/spec.md), [plan.md](/workspaces/it-service-desk/specs/plan.md), [tasks.md](/workspaces/it-service-desk/specs/tasks.md)).
- IDs: US-01 Alta #6, US-02 Consulta #7, US-03 Estado y auditoría #8. Implementadas y fusionadas en `develop` (PR #11 y #12); issues cerradas y en Done.
- Decisiones (spec §6): transiciones de estado libres, incluida la identidad, que se audita; recorte antes de validar longitud; `description` y `created_at` en la respuesta; `404` sin auditar; CA-03.5 se prueba con US-01.
- Auditoría: `PATCH /tickets/{id}/status` escribe `tickets` y `audit` en una transacción `BEGIN IMMEDIATE` con rollback ante fallo.
- Pruebas: `ruff` sin errores; `pytest` en verde; cobertura ≥ 80 %.
- Security: hallazgos 1-4 resueltos.
- Próximo paso: sección 09, CI/CD.
- Experimentos de contexto (sección 04): ver docs/experimentos-contexto.md.

## Plan de traspasos
Estado: plan ejecutado. US-01 y US-02 en la PR #11 y US-03 en la PR #12, fusionadas en `develop`. Se conserva como referencia.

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
