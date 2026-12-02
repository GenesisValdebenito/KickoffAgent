# Endurecimiento de seguridad - fase 1

## API
Los endpoints `POST /ask`, `GET /logs`, `GET /metrics` y `POST /eval` exigen encabezado `X-API-Key`. `GET /health` permanece público para verificar disponibilidad.

Configure `KICKOFF_API_KEY` como secreto del backend con un valor aleatorio largo. No incluya esta clave en JavaScript público ni la almacene en repositorios. Sin clave configurada, los endpoints protegidos responden 503; con clave ausente o incorrecta, 401.

Ejemplo local (reemplazar por una clave propia):
```bash
curl -H "X-API-Key: SU_CLAVE" http://127.0.0.1:8000/metrics
```

**Compatibilidad:** actualizar los HTTP Request de n8n (W1/W2/W3) para enviar `X-API-Key` mediante credenciales seguras. No activar los cambios en producción hasta configurar las credenciales. Los usuarios finales deben autenticarse mediante un backend/proxy; una clave global compartida no reemplaza permisos por usuario ni controles de cuotas.

## Guardrails
Los evaluadores solo aceptan el texto exacto `true` o `false`; un fallo del proveedor o una respuesta ambigua provoca un error de validación y una respuesta 503. La API bloquea respuestas clasificadas como no adecuadas con HTTP 422 y no expone el contenido rechazado. Los efectos secundarios de herramientas ya ejecutadas **no se revierten** con esta validación.

## Supabase
El archivo `supabase/schema.sql` elimina políticas públicas de lectura y revoca privilegios `anon` y `authenticated` en las tablas de observabilidad. Para bases existentes, **aplicar manualmente y revisar dependencias** antes de migrar: puede interrumpir dashboards que consulten con una clave pública. Usar accesos server-side con `service_role`; nunca exponer esa clave al navegador.

## Pruebas
`python -m pytest -v tests/` ejecuta todos los archivos de pruebas. `tests/test_security.py` verifica credenciales y comportamiento fail-closed. Las pruebas que dependen del LLM pueden requerir claves configuradas; no debe interpretarse una prueba omitida como aprobada.

## Pendiente para producción
- Autenticación de usuarios y autorización por proyecto y sesión.
- Rate limiting, límites de tamaño, tiempo de ejecución y cuotas del LLM.
- Redacción de datos personales en logs y política de retención.
- Separación real de colecciones RAG y almacenamiento por tenant.
- Pruebas end-to-end y de carga, escaneo de dependencias y supervisión de errores.
