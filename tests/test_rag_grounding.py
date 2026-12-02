"""Pruebas deterministas de grounding sin invocar un modelo externo."""
from langchain_core.documents import Document
import src.kickoff_agent as agent


class RecuperadorFalso:
    def __init__(self, documentos):
        self.documentos = documentos

    def invoke(self, consulta):
        return self.documentos


def test_sin_documentos_no_se_inventa_evidencia(monkeypatch):
    monkeypatch.setattr(agent, "retriever", RecuperadorFalso([]))
    texto = agent.consultar_documentacion_proyecto.invoke({"consulta": "presupuesto"})
    assert "No se encontró información relevante" in texto
    assert "12.000.000" not in texto


def test_cita_pdf_usa_pagina_real_y_elimina_duplicados(monkeypatch):
    d = Document(page_content="Requisito RF-10: autenticación.", metadata={"source": "contrato.pdf", "page": 2})
    monkeypatch.setattr(agent, "retriever", RecuperadorFalso([d, d]))
    texto = agent.consultar_documentacion_proyecto.invoke({"consulta": "RF-10"})
    assert "contrato.pdf, Pág. 3" in texto
    assert texto.count("Requisito RF-10") == 1


def test_no_inventa_pagina_si_no_existe(monkeypatch):
    d = Document(page_content="Presupuesto aprobado.", metadata={"source": "acta.md"})
    monkeypatch.setattr(agent, "retriever", RecuperadorFalso([d]))
    texto = agent.consultar_documentacion_proyecto.invoke({"consulta": "presupuesto"})
    assert "Fuente: acta.md" in texto
    assert "Pág." not in texto


def test_datos_demo_se_identifican(monkeypatch):
    d = Document(page_content="Inversión hipotética.", metadata={"source": "ejemplo.pdf", "demo": True})
    monkeypatch.setattr(agent, "retriever", RecuperadorFalso([d]))
    texto = agent.consultar_documentacion_proyecto.invoke({"consulta": "inversión"})
    assert "[DATOS DE DEMOSTRACIÓN]" in texto


def test_no_indexa_documentos_ficticios_por_defecto():
    indice = agent.inicializar_vectorstore()
    assert indice._collection.count() == 0
