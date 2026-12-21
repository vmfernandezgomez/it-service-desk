# Especificación aprobable
US-01 POST /tickets: title (1–120 caracteres, sin blancos solos), description (1–1000), priority low/medium/high; devuelve 201, id y status open.
US-02 GET /tickets devuelve lista; GET /tickets/{id} devuelve registro o 404.
US-03 PATCH /tickets/{id}/status acepta open/in_progress/resolved; devuelve registro o 404; registra transición en tabla audit.
Entradas inválidas: 422. SQLite parametrizado. Sin autenticación: demostración local con puerto privado. No PII. Swagger /docs es la interfaz.