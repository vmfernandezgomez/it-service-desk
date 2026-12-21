# Plan — API de incidencias

Referencia: [spec.md](/workspaces/it-service-desk/specs/spec.md).

## 1. Orden de entrega

| Fase | Historia | Dependencia | Resultado verificable |
|---|---|---|---|
| 0 | Base de datos | — | Tablas `tickets` y `audit` creadas por inicialización idempotente. |
| 1 | US-01 Crear | Fase 0 | `POST /tickets` cumple CA-01.x. |
| 2 | US-02 Consultar | Fase 1 (necesita datos y respuesta de creación) | `GET /tickets` y `GET /tickets/{id}` cumplen CA-02.x. |
| 3 | US-03 Cambiar estado | Fase 1 y 2 (necesita tickets y lectura para verificar) | `PATCH` cumple CA-03.x y audita. |
| 4 | Transversal | Fases 1–3 | CA-T.x y revisión SEC-01. |

## 2. Decisiones de diseño

- **Framework**: FastAPI, para que Swagger en `/docs` sea la interfaz y la validación de entrada devuelva `422` de forma nativa.
- **Persistencia**: SQLite con `sqlite3` de la biblioteca estándar y consultas con marcadores `?`. No se introduce ORM.
- **Validación**: modelos Pydantic para cuerpos y parámetros; `Literal["low","medium","high"]` y `Literal["open","in_progress","resolved"]` para enums; `StringConstraints` con `min_length`/`max_length` y recorte de espacios.
- **Transacciones**: el `PATCH` actualiza `tickets` e inserta en `audit` en una única transacción.
- **Errores**: `HTTPException(404)` sin detalle interno; no se activa el modo debug.
- **Ejecución**: servidor local (`uvicorn` en `127.0.0.1`), puerto no publicado.
- **Estructura**: código en `app/` (según la instrucción `app/**/*.py`); tests en `tests/` (según `tests/**/*.py`).

## 3. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Transiciones de estado no definidas | Confirmar §6 de la spec antes de la fase 3. |
| Inyección SQL | Solo consultas parametrizadas; test CA-03.5. |
| Fuga de trazas en errores | Test CA-03.6; no exponer excepciones. |
| Auditoría fuera de transacción | Actualización y auditoría en el mismo `commit`. |

## 4. Verificación

- Tests automatizados por fase cubriendo cada criterio CA-xx.
- Revisión manual de `/docs` para CA-T.1.
- Comprobación de que solo existen las rutas de la spec (CA-T.2).
