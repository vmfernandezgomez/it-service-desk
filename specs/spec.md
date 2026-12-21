# Especificación — API de incidencias (Contoso IT)

Fuentes: [brief.md](/workspaces/it-service-desk/docs/input/brief.md), [contrato-api.md](/workspaces/it-service-desk/docs/input/contrato-api.md), [security-policy.md](/workspaces/it-service-desk/docs/security-policy.md) (SEC-01).

## 1. Alcance

API REST local para registrar, consultar y cambiar el estado de incidencias ficticias.

Incluido:
- Crear incidencias (US-01), listarlas y obtener una por id (US-02), cambiar su estado con auditoría (US-03).
- Persistencia en SQLite con consultas parametrizadas.
- Swagger UI en `/docs` como única interfaz.

Excluido:
- Interfaz HTML adicional, autenticación, autorización, paginación, borrado, edición de título/descripción/prioridad, PII, publicación de puertos fuera de demostración local.

## 2. Modelo de datos

### Tabla `tickets`
| Campo | Tipo | Reglas |
|---|---|---|
| `id` | INTEGER PK | Autoincremental, asignado por el servidor. |
| `title` | TEXT | Obligatorio. Ver §3.1. |
| `description` | TEXT | Obligatorio. Ver §3.1. |
| `priority` | TEXT | Enum `low`, `medium`, `high`. |
| `status` | TEXT | Enum `open`, `in_progress`, `resolved`. Valor inicial `open`. |
| `created_at` | TEXT | ISO 8601 UTC, asignado por el servidor. |

### Tabla `audit`
| Campo | Tipo | Reglas |
|---|---|---|
| `id` | INTEGER PK | Autoincremental. |
| `ticket_id` | INTEGER | FK a `tickets.id`. |
| `from_status` | TEXT | Estado anterior. |
| `to_status` | TEXT | Estado nuevo. |
| `changed_at` | TEXT | ISO 8601 UTC, asignado por el servidor. |

## 3. Requisitos funcionales

### 3.1 US-01 — Crear incidencia
- Endpoint: `POST /tickets`.
- Body JSON: `title`, `description`, `priority`.
- `title`: string, 1–120 caracteres, no puede estar formado solo por espacios en blanco. Se almacena sin espacios iniciales ni finales.
- `description`: string, 1–1000 caracteres, no puede estar formado solo por espacios en blanco. Se almacena sin espacios iniciales ni finales.
- `priority`: `low` | `medium` | `high`. Obligatorio.
- Respuesta `201 Created` con el registro: `id`, `title`, `description`, `priority`, `status` (= `open`), `created_at`.
- Entrada inválida (campo ausente, tipo incorrecto, longitud fuera de rango, solo blancos, prioridad no válida) → `422`. No se crea registro.

### 3.2 US-02 — Consultar incidencias
- `GET /tickets` → `200` con lista de registros, ordenada por `id` ascendente. Lista vacía `[]` si no hay registros.
- `GET /tickets/{id}` → `200` con el registro, o `404` si no existe.
- `id` no entero → `422`.

### 3.3 US-03 — Cambiar estado
- Endpoint: `PATCH /tickets/{id}/status`.
- Body JSON: `{"status": "open" | "in_progress" | "resolved"}`.
- Si el id no existe → `404`, sin registrar auditoría.
- Si `status` no pertenece al enum → `422`, sin modificar el ticket ni registrar auditoría.
- Éxito → `200` con el registro actualizado.
- Cada cambio aceptado inserta una fila en `audit` con `from_status`, `to_status` y `changed_at`, en la misma transacción que la actualización del ticket.
- Transiciones: cualquier transición entre estados válidos está permitida (incluida la misma de estado a sí mismo, que se acepta y se audita).

## 4. Requisitos no funcionales (SEC-01)
- Toda entrada se valida con el esquema del framework antes de tocar la base de datos.
- SQL exclusivamente parametrizado; prohibido concatenar valores de entrada.
- Sin secretos en código ni en el repositorio. Sin PII en datos ni logs.
- Sin autenticación: la API se ejecuta solo en local, en un puerto privado no publicado.
- Los errores no exponen trazas, rutas internas ni detalles de SQL. Solo códigos HTTP y mensajes de validación.
- La auditoría registra todos los cambios de estado aceptados.

## 5. Criterios de aceptación verificables

### US-01
- CA-01.1: `POST /tickets` válido devuelve `201`, `id` entero, `status` = `open`.
- CA-01.2: `title` de 120 caracteres → `201`; de 121 → `422`.
- CA-01.3: `title` = `"   "` → `422`; `description` = `"   "` → `422`.
- CA-01.4: `description` vacía o de 1001 caracteres → `422`.
- CA-01.5: `priority` = `"critical"` o ausente → `422`.
- CA-01.6: Tras un `422`, `GET /tickets` no incluye ningún registro nuevo.

### US-02
- CA-02.1: `GET /tickets` tras crear dos incidencias devuelve ambas en orden de `id`.
- CA-02.2: `GET /tickets/{id}` existente → `200` con el mismo cuerpo que devolvió el `POST`.
- CA-02.3: `GET /tickets/999999` → `404`.
- CA-02.4: `GET /tickets/abc` → `422`.

### US-03
- CA-03.1: `PATCH /tickets/{id}/status` con `"in_progress"` → `200`, `status` = `in_progress` en la respuesta y en `GET /tickets/{id}`.
- CA-03.2: Cada PATCH aceptado genera exactamente una fila en `audit` con `from_status` previo y `to_status` nuevo.
- CA-03.3: `PATCH` sobre id inexistente → `404` y ninguna fila nueva en `audit`.
- CA-03.4: `PATCH` con `"closed"` o sin `status` → `422`; el estado del ticket y `audit` no cambian.
- CA-03.5: Ninguna consulta SQL usa interpolación de valores de entrada (verificable por revisión de código y por test con título que contenga `'; DROP TABLE tickets; --` que se almacena literalmente).
- CA-03.6: Una respuesta de error no contiene trazas Python ni texto de SQL.

### Transversal
- CA-T.1: `/docs` (Swagger) lista los cuatro endpoints con sus esquemas.
- CA-T.2: Ninguna otra ruta se añade ni modifica por este trabajo.

## 6. Decisiones aceptadas
1. **Transiciones de estado**: cualquier transición entre estados válidos está permitida, incluida la identidad (p. ej. `open` → `open`), que se acepta y se audita. No hay máquina de estados restringida.
2. **Recorte de espacios**: `title` y `description` se recortan antes de validar; las longitudes mínima y máxima se evalúan sobre el valor recortado, que es el que se almacena.
3. **Campos de respuesta**: la respuesta incluye `description` y `created_at` además de `id` y `status`, que son los que exige el contrato.
4. **Paginación**: no se implementa; el listado devuelve todos los registros.
5. **Auditoría de creación**: no se registra fila en `audit` al crear; solo se auditan los cambios de estado.
6. **Ubicación de CA-03.5**: la prueba de inyección SQL sobre `title` se implementa con US-01, porque usa `POST /tickets`; en US-03 se comprueba además que el `UPDATE` y el `INSERT` en `audit` están parametrizados.

Estado: aprobada para el laboratorio
