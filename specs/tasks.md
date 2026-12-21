# Tareas — API de incidencias

Referencias: [spec.md](/workspaces/it-service-desk/specs/spec.md), [plan.md](/workspaces/it-service-desk/specs/plan.md).

Estado inicial de todas las tareas: pendiente.

## Fase 0 — Base de datos

- **T-00**: Crear inicialización de esquema con tablas `tickets` y `audit` (idempotente).
  - Hecho cuando: el esquema coincide con §2 de la spec y la inicialización puede ejecutarse dos veces sin error.

## US-01 — Crear incidencia (depende de T-00)

- **T-01**: Modelo de entrada con validación de `title` (1–120, sin solo blancos, recortado) y `description` (1–1000, mismas reglas).
  - Hecho cuando: CA-01.2, CA-01.3 y CA-01.4 pasan en tests.
- **T-02**: Validación de `priority` con enum `low|medium|high`.
  - Hecho cuando: CA-01.5 pasa.
- **T-03**: Endpoint `POST /tickets` con inserción parametrizada y respuesta `201`.
  - Hecho cuando: CA-01.1 y CA-01.6 pasan.

## US-02 — Consultar incidencias (depende de T-03)

- **T-04**: Endpoint `GET /tickets` ordenado por `id` ascendente.
  - Hecho cuando: CA-02.1 pasa.
- **T-05**: Endpoint `GET /tickets/{id}` con `404` si no existe.
  - Hecho cuando: CA-02.2, CA-02.3 y CA-02.4 pasan.

## US-03 — Cambiar estado (depende de T-05)

- **T-06**: Endpoint `PATCH /tickets/{id}/status` con enum `open|in_progress|resolved`, `404` y `422`.
  - Hecho cuando: CA-03.1, CA-03.3 y CA-03.4 pasan.
  - Requiere confirmar la decisión 1 de la spec (transiciones).
- **T-07**: Auditoría transaccional de cada transición aceptada.
  - Hecho cuando: CA-03.2 pasa y un fallo al insertar en `audit` revierte la actualización del ticket.
- **T-08**: Pruebas de seguridad de entrada.
  - Hecho cuando: CA-03.5 y CA-03.6 pasan.

## Transversal (depende de T-08)

- **T-09**: Verificar Swagger y rutas.
  - Hecho cuando: CA-T.1 y CA-T.2 se cumplen (revisión manual de `/docs` y listado de rutas).
