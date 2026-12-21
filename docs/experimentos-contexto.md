# Experimentos de contexto — plan de US-01

Prompt (idéntico en ambos): «Con los archivos adjuntos, propón un plan para implementar US-01. Incluye pasos, validaciones y pruebas. No generes código, no modifiques archivos y no consultes otros archivos del workspace. Muéstrame los tokens totales utilizados en esta conversación.»

## Experimento A — contexto amplio
- Adjuntos: docs/input/brief.md, docs/input/contrato-api.md, specs/spec.md, docs/security-policy.md, docs/project-state.md. Además quedó adjunto por error .github/prompts/implement.prompt.md.
- Modo / modelo: Agent / Claude Haiku 5.5
- Tiempo aproximado: no anotado
- Archivos y herramientas observados: declara usar solo los adjuntos; no consultó plan.md ni tasks.md.
- Cobertura: CA-01.1 a CA-01.6 cubiertos, un test por criterio.
- Validaciones: longitudes, blancos tras recorte, enum de prioridad, 422 sin crear registro.
- Seguridad: SQL parametrizado, test con `'; DROP TABLE tickets; --`, sin PII en logs, ruta de BD por configuración, puerto local.
- Añadidos propios: propone filtrar del 422 el valor rechazado (interpretación de SEC-01, no requisito explícito).
- Omisiones: no alinea con T-00..T-09 (no tenía tasks.md); no prueba el recorte de espacios.
- Llamadas / tokens / coste: no disponible.

## Experimento B — contexto reducido
- Adjuntos: specs/spec.md, docs/project-state.md.
- Modo / modelo: Agent / Claude Haiku 5.5
- Tiempo aproximado: no anotado
- Archivos y herramientas observados: cita backend.instructions.md y tests.instructions.md (instrucciones cargadas automáticamente). Menciona que se había deshecho un cambio en project-state.md, información que no estaba en los adjuntos: usó contexto del workspace además de los archivos indicados.
- Cobertura: CA-01.1 a CA-01.6 cubiertos.
- Validaciones: longitudes, blancos tras recorte, enum de prioridad, 422 sin crear registro; el cliente no puede enviar id, status ni created_at.
- Seguridad: SQL parametrizado y errores sin trazas; sin test de inyección SQL, sin mención a PII ni a puerto local.
- Añadidos propios: test del recorte (§6.2), tests que deben fallar sin implementación, criterio de terminado.
- Omisiones: controles SEC-01 que en A venían de security-policy.md y del contrato.
- Llamadas / tokens / coste: no disponible.

## Conclusión
Ambos planes cubren los criterios de aceptación de US-01. Con la política de seguridad y el contrato adjuntos (A), el plan incluye más controles de SEC-01; con solo la especificación y el estado (B), esos controles se pierden, aunque las pruebas quedan mejor estructuradas. Las diferencias no se deben solo a los adjuntos: en B influyeron las instrucciones cargadas automáticamente y el estado del workspace. No hay datos visibles de tokens ni coste, así que no se puede afirmar ahorro.
