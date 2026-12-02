"""Límites de entrada y tratamiento de errores del servicio."""
from fastapi.testclient import TestClient
from api import server


def test_limites_en_consultas(monkeypatch):
    monkeypatch.setenv("KICKOFF_API_KEY", "clave-de-prueba")
    client = TestClient(server.app)
    h = {"X-API-Key": "clave-de-prueba"}
    assert client.post("/ask", headers=h, json={"pregunta": ""}).status_code == 422
    assert client.post("/ask", headers=h, json={"pregunta": "x" * 4001}).status_code == 422
    assert client.post("/ask", headers=h, json={"pregunta": "hola", "thread_id": "../otro"}).status_code == 422
    assert client.get("/logs?limite=0", headers=h).status_code == 422
    assert client.get("/logs?limite=1001", headers=h).status_code == 422
    assert client.post("/eval?limite=0", headers=h).status_code == 422
    assert client.post("/eval?limite=16", headers=h).status_code == 422


def test_error_interno_no_filtra_informacion(monkeypatch):
    monkeypatch.setenv("KICKOFF_API_KEY", "clave-de-prueba")
    monkeypatch.setattr(server, "agent_executor", object())
    monkeypatch.setattr(server, "validar_entrada", lambda _: {"pii": False})

    def fallar(*args, **kwargs):
        raise RuntimeError("Información interna sensible: no revelar")

    monkeypatch.setattr(server, "invocar_agente_seguro", fallar)
    result = TestClient(server.app).post(
        "/ask",
        headers={"X-API-Key": "clave-de-prueba"},
        json={"pregunta": "Resume los requerimientos"},
    )
    assert result.status_code == 502
    assert "Información interna sensible" not in result.text
