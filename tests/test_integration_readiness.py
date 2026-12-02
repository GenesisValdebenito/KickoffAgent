"""Contrato de integración n8n, telemetría y esquema de logs."""
import json
from pathlib import Path

import observability.telemetry as telemetry

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = [
    "W1_eval_loop.json",
    "W2_alertas.json",
    "W3_carga_logs.json",
]


def test_workflows_inactivos_con_autenticacion_api():
    for name in WORKFLOWS:
        data = json.loads((ROOT / "n8n" / "workflows" / name).read_text(encoding="utf-8"))
        assert data["active"] is False
        assert data["connections"]
        llamados = [node for node in data["nodes"] if node["name"] in ("POST /eval", "GET /metrics", "GET /logs")]
        assert len(llamados) == 1
        node = llamados[0]
        assert "KICKOFF_API_URL" in node["parameters"]["url"]
        headers = node["parameters"]["headerParameters"]["parameters"]
        assert any(h["name"] == "X-API-Key" and "KICKOFF_API_KEY" in h["value"] for h in headers)


def test_supabase_url_configurable_sin_credenciales_embebidas():
    for name in ("W1_eval_loop.json", "W3_carga_logs.json"):
        data = json.loads((ROOT / "n8n" / "workflows" / name).read_text(encoding="utf-8"))
        inserts = [node for node in data["nodes"] if node["name"] == "Insertar en Supabase"]
        assert len(inserts) == 1
        assert "$env.SUPABASE_URL" in inserts[0]["parameters"]["url"]


def test_w1_frecuencia_y_conexiones_coherentes():
    data = json.loads((ROOT / "n8n/workflows/W1_eval_loop.json").read_text(encoding="utf-8"))
    nombres = {node["name"] for node in data["nodes"]}
    assert "Cada 6 horas" in nombres
    assert "Cada 6 horas" in data["connections"]
    assert all(origen in nombres for origen in data["connections"])
    assert all(enlace["node"] in nombres for lista in data["connections"].values() for grupo in lista["main"] for enlace in grupo)


def test_telemetria_no_se_inicia_sin_endpoint(monkeypatch):
    monkeypatch.delenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)
    monkeypatch.setattr(telemetry, "_inicializado", False)
    assert telemetry.configurar_telemetria() is False


def test_carga_logs_define_indice_unico():
    sql = (ROOT / "supabase/schema.sql").read_text(encoding="utf-8").lower()
    assert "unique index if not exists logs_trace_id_unique" in sql
    assert "on public.logs (trace_id)" in sql
