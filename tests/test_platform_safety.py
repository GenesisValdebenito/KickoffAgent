"""Seguridad de persistencia y privacidad de la observabilidad."""
import pytest
from src import tools as herramientas
from src.exporters import exportar_informe_multiformato
from observability import logger


def test_logs_no_guardan_contenido_por_defecto(monkeypatch, tmp_path):
    monkeypatch.delenv("KICKOFF_LOG_CONTENT", raising=False)
    monkeypatch.setattr(logger, "LOG_FILE", tmp_path / "logs.jsonl")

    class Mensaje:
        name = None
        tool_calls = []
        content = "Respuesta con dato confidencial"

    registro = logger.registrar_ejecucion(
        "sesion1", [("user", "Pregunta confidencial")],
        {"messages": [Mensaje()]}, 10.0, error="RuntimeError: credencial privada"
    )
    assert registro["entrada"] == []
    assert registro["salida"] == ""
    assert registro["error"] == "RuntimeError"
    texto = logger.LOG_FILE.read_text(encoding="utf-8")
    assert "Pregunta confidencial" not in texto
    assert "Respuesta con dato confidencial" not in texto
    assert "credencial privada" not in texto


def test_logs_modo_diagnostico_explicito(monkeypatch, tmp_path):
    monkeypatch.setenv("KICKOFF_LOG_CONTENT", "true")
    monkeypatch.setattr(logger, "LOG_FILE", tmp_path / "logs.jsonl")
    registro = logger.registrar_ejecucion("sesion", [("user", "consulta prueba")], {"messages": []}, 1)
    assert registro["entrada"][0]["content"] == "consulta prueba"


@pytest.mark.parametrize("nombre", ["../fuera.md", "carpeta/archivo.md", "datos.pdf", ".md"])
def test_edicion_no_acepta_rutas_o_formatos_invalidos(tmp_path, monkeypatch, nombre):
    monkeypatch.setattr(herramientas, "OUTPUT_DIR", tmp_path)
    with pytest.raises(ValueError):
        herramientas._ruta_salida_segura(nombre, {".md", ".txt"})


def test_no_se_editan_symlinks(tmp_path, monkeypatch):
    monkeypatch.setattr(herramientas, "OUTPUT_DIR", tmp_path)
    destino = tmp_path / "real.md"
    destino.write_text("contenido original")
    enlace = tmp_path / "link.md"
    try:
        enlace.symlink_to(destino)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks no disponibles en este entorno")
    with pytest.raises(ValueError, match="simbólicos"):
        herramientas._ruta_salida_segura("link.md", {".md"})


@pytest.mark.parametrize("nombre", ["../salida", "..", "carpeta/documento", "nombre con espacios"])
def test_exportador_rechaza_nombres_inseguros(tmp_path, nombre):
    with pytest.raises(ValueError):
        exportar_informe_multiformato("# Texto", nombre, tmp_path, "md")


def test_exportador_sigue_permitiendo_nombres_normales(tmp_path):
    resultado = exportar_informe_multiformato("# Acta", "acta_final", tmp_path, "md")
    assert "md" in resultado["archivos"]
    assert (tmp_path / "acta_final.md").exists()
