"""Regresiones de seguridad de la API y guardrails."""
import pytest
from fastapi.testclient import TestClient
from api import server
from guardrails import guardrails


def test_api_rechaza_peticion_sin_clave(monkeypatch):
    monkeypatch.setenv("KICKOFF_API_KEY", "clave-de-pruebas-larga")
    client = TestClient(server.app)
    assert client.get("/logs").status_code == 401
    assert client.get("/metrics", headers={"X-API-Key": "incorrecta"}).status_code == 401
    assert client.get("/metrics", headers={"X-API-Key": "clave-de-pruebas-larga"}).status_code == 200


def test_api_cerrada_sin_configuracion(monkeypatch):
    monkeypatch.delenv("KICKOFF_API_KEY", raising=False)
    assert TestClient(server.app).get("/logs").status_code == 503


def test_guardrail_falla_cerrado():
    class JuezQueFalla:
        def invoke(self, prompt):
            raise TimeoutError("sin conexión")
    with pytest.raises(RuntimeError):
        guardrails._evaluar("pii", "Evalúa {texto}", "dato", JuezQueFalla())


def test_guardrail_rechaza_respuesta_ambigua():
    class JuezAmbiguo:
        def invoke(self, prompt):
            return type("Respuesta", (), {"content": "true o false"})()
    with pytest.raises(RuntimeError):
        guardrails._evaluar("pii", "Evalúa {texto}", "dato", JuezAmbiguo())


def test_salida_rechazada_no_se_entrega(monkeypatch):
    monkeypatch.setenv("KICKOFF_API_KEY", "clave-de-pruebas-larga")
    monkeypatch.setattr(server, "agent_executor", object())
    monkeypatch.setattr(server, "validar_entrada", lambda texto: {"pii": False})
    monkeypatch.setattr(server, "validar_salida", lambda texto: False)
    class Mensaje:
        content = "contenido que no debe entregarse"
        name = None
        tool_calls = []
    monkeypatch.setattr(server, "invocar_agente_seguro", lambda *args, **kwargs: {"messages": [Mensaje()]})
    response = TestClient(server.app).post("/ask", headers={"X-API-Key": "clave-de-pruebas-larga"}, json={"pregunta": "¿Qué es RAG?"})
    assert response.status_code == 422
    assert "contenido que no debe entregarse" not in response.text
