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
- Implementación de US-03 (#8). US-01 (#6) y US-02 (#7) implementadas en `feature/tickets`, sin fusionar.
- Pruebas de US-03. Las de US-01 y US-02 están ejecutadas (ver P7).

## P7 Contexto
- IDs: US-01 (#6), US-02 (#7), US-03 (#8). Rama `feature/tickets`, sin fusionar a `develop`.
- Implementado: US-01 y US-02 en [app/main.py](/workspaces/it-service-desk/app/main.py) y [app/db.py](/workspaces/it-service-desk/app/db.py). US-03 no implementada.
- Decisiones (spec §6, aceptadas): transiciones libres (incluida la identidad); recorte antes de validar longitud; `description` y `created_at` en la respuesta; CA-03.5 se prueba con US-01.
- Pruebas: `ruff` sin errores; `pytest` en verde; cobertura 100 % (ejecutadas por la persona en `tests/`).
- API probada en `/docs`: POST 201, GET lista, GET 404 y GET 200.
- Security (skill security-audit): hallazgos 1-3 corregidos (422 sin valor rechazado; README con 127.0.0.1 y puerto Private; aviso de no PII). Pendiente para US-03: hallazgo 4 (auditoría de cambios de estado).
- Próximo paso: abrir la PR de `feature/tickets` hacia `develop`. No fusionada; issues #6 y #7 abiertas.
- Experimentos de contexto (sección 04): ver docs/experimentos-contexto.md.

## P2 Implementación US-01 y US-02
- Implementado: T-00 (esquema `tickets` y `audit`, idempotente), T-01 a T-05. US-03 no implementada.
- Archivos: [app/main.py](/workspaces/it-service-desk/app/main.py), [app/db.py](/workspaces/it-service-desk/app/db.py).
- Decisiones: ruta de SQLite en variable `TICKET_DB` (por defecto `tickets.db`), leída en cada operación para aislar pruebas; la tabla `audit` se crea en T-00 pero no se escribe hasta US-03; `Title`/`Description` recortan antes de validar longitud (spec §6.2).
- Pruebas: verificación ad hoc previa con `TestClient` sobre BD temporal (28 comprobaciones correctas). Tests en `tests/` y cobertura: ver P7.
- Security: resuelto el hallazgo sobre el `422` que incluía el valor rechazado (ver P7).
- Commits locales en `feature/tickets`; la rama se publica para abrir la PR.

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
