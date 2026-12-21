# Estado
Objetivo: crear API de incidencias.
Completado: infraestructura. Especificaciones: [spec.md](/workspaces/it-service-desk/specs/spec.md), [plan.md](/workspaces/it-service-desk/specs/plan.md), [tasks.md](/workspaces/it-service-desk/specs/tasks.md) (US-01 a US-03).
Pendiente: confirmar decisiones de spec §6 y código.
Próximo paso: confirmar transiciones de estado (spec §6.1) e implementar T-00 de tasks.md.

Decisiones abiertas: transiciones libres (incluida la identidad), recorte de espacios antes de validar longitud, campos `description` y `created_at` en la respuesta.
Pruebas: no aplican (solo documentación; no hay código ni tests).
