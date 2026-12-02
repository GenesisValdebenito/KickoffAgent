# Integración n8n de KickoffAgent

Los workflows son **plantillas versionadas**: actualizar los workflows ya importados manualmente o volver a importarlos tras revisar las conexiones. Los JSON del repositorio no modifican automáticamente la instancia activa.

## Requisitos
- API FastAPI en una red accesible desde n8n, con `KICKOFF_API_KEY` aleatoria y suficientemente larga.
- El mismo valor de `KICKOFF_API_KEY` configurado en n8n como secreto del servidor. **No usarlo en JavaScript público**. Los nodos HTTP envían `X-API-Key`.
- `KICKOFF_API_URL`, por defecto `http://host.docker.internal:8000`.
- Para Supabase: `SUPABASE_URL` y `SUPABASE_SERVICE_KEY` (solo servidor). Revisar el SQL y la ausencia de duplicados antes de aplicar `supabase/schema.sql`.
- Para alertas: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `UMBRAL_TASA_ERROR`, `UMBRAL_P95_MS`.

## Iniciar
Configurar las variables en un archivo de entorno **fuera del repositorio** y ejecutar:

```bash
docker compose --env-file .env -f n8n/docker-compose.yml up -d
```

El archivo `n8n/docker-compose.yml` exporta al contenedor las variables necesarias para los nodos. Restringir acceso a la interfaz de administración de n8n y configurar autenticación propia de la versión instalada; no depender de una contraseña de ejemplo.

## Workflows
| Archivo | Frecuencia | Función | Requisito |
| --- | --- | --- | --- |
| `W1_eval_loop.json` | 6 horas | Evalúa dataset y carga resultados | **Solo entorno DEMO**, `KICKOFF_DEMO_MODE=true` en la API y proveedor LLM configurado |
| `W2_alertas.json` | 15 minutos | Consulta métricas y envía Telegram | Credenciales de API y Telegram |
| `W3_carga_logs.json` | 30 minutos | Carga eventos en Supabase | API autenticada, service role privada y índice único en `logs.trace_id` |

Los JSON se entregan con `active=false` para evitar ejecuciones prematuras. **No activar W1 en producción**: las evaluaciones actuales usan un dataset sintético. Activar W2/W3 solo tras comprobar que las conexiones y permisos funcionan.

La combinación `on_conflict=trace_id` de W3 exige índice único en esa columna. Para instalaciones existentes, este diagnóstico detecta conflictos antes de aplicar el esquema:

```sql
select trace_id, count(*)
from public.logs
where trace_id is not null
group by trace_id
having count(*) > 1;
```

Si hay duplicados, **no** ejecutar migraciones destructivas automáticamente; decidir una política de conservación y deduplicación. Si la carga se ejecuta varias veces, el índice evita registros duplicados por `trace_id`.

## Comprobación
```bash
curl http://localhost:8000/health
curl -H "X-API-Key: TU_CLAVE" http://localhost:8000/metrics
curl -H "X-API-Key: TU_CLAVE" "http://localhost:8000/logs?limite=5"
```

El endpoint `POST /eval` solo debe ejecutarse con `KICKOFF_DEMO_MODE=true` en un entorno de evaluación. Evitar enviar logs históricos o resultados reales a un proyecto Supabase equivocado. Las políticas RLS y los grants deben verificarse en el proyecto **correcto** antes de cualquier cambio.
