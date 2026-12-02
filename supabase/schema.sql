-- Esquema mínimo para la observabilidad de KickoffAgent en Supabase.
-- Ejecutar en el SQL Editor del proyecto.

create table if not exists public.logs (
  id bigint generated always as identity primary key,
  trace_id text,
  thread_id text,
  tipo text,
  timestamp timestamptz,
  ruta text,
  herramientas jsonb default '[]'::jsonb,
  chunks_recuperados integer default 0,
  latencia_ms numeric,
  tokens jsonb default '{}'::jsonb,
  error text,
  salida text,
  creado_en timestamptz default now()
);

create table if not exists public.evals (
  id bigint generated always as identity primary key,
  fecha timestamptz,
  resumen jsonb default '{}'::jsonb,
  detalle jsonb default '[]'::jsonb,
  creado_en timestamptz default now()
);

create table if not exists public.metricas (
  id bigint generated always as identity primary key,
  fecha timestamptz default now(),
  total_ejecuciones integer,
  total_errores integer,
  tasa_error numeric,
  latencia_promedio_ms numeric,
  latencia_p95_ms numeric,
  herramientas jsonb default '{}'::jsonb,
  rutas jsonb default '{}'::jsonb
);

-- Necesario para W3: on_conflict=trace_id requiere una restricción UNIQUE.
-- En instalaciones existentes, revisar y resolver registros duplicados ANTES de aplicar.
create unique index if not exists logs_trace_id_unique on public.logs (trace_id);

alter table public.logs enable row level security;
alter table public.evals enable row level security;
alter table public.metricas enable row level security;

-- Se revocan políticas permisivas heredadas. Solo el backend con service_role
-- debe consultar estos datos; nunca exponer la clave service_role al cliente.
drop policy if exists "lectura_logs" on public.logs;
drop policy if exists "lectura_evals" on public.evals;
drop policy if exists "lectura_metricas" on public.metricas;
revoke all on public.logs, public.evals, public.metricas from anon, authenticated;
