import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import pytest
import numpy_financial as npf
from src.kickoff_agent import (
    inicializar_vectorstore,
    consultar_documentacion_proyecto,
    agent_executor
)
from src.tools import (
    calcular_metricas_financieras,
    guardar_informe_kickoff,
    sumar,
    restar,
    multiplicar,
    dividir,
    OUTPUT_DIR
)

def test_herramienta_financiera_van_positivo():
    """Valida el cálculo determinista de métricas con flujos de proyecto viable."""
    resultado = calcular_metricas_financieras.invoke({
        "inversion_inicial": 12000000.0,
        "flujos_caja": [4500000.0, 5000000.0, 6200000.0],
        "tasa_descuento": 0.10
    })
    
    assert resultado["inversion_inicial"] == 12000000.0
    assert resultado["van"] == 881292.26
    assert resultado["tir"] == "13.9%"
    assert resultado["roi_porcentual"] == "30.83%"
    assert resultado["pri_estimado"] == "3 periodos"
    assert "Financieramente Viable" in resultado["conclusion_tecnica"]

def test_herramienta_financiera_van_negativo():
    """Valida el rechazo determinista ante proyecto con pérdida."""
    resultado = calcular_metricas_financieras.invoke({
        "inversion_inicial": 10000000.0,
        "flujos_caja": [1000000.0, 1000000.0, 1000000.0],
        "tasa_descuento": 0.15
    })
    
    assert resultado["van"] < 0
    assert "No Viable" in resultado["conclusion_tecnica"]

def test_recuperacion_semantica_rag():
    """Valida que el vectorstore y el retriever recuperen documentos con metadatos."""
    vs = inicializar_vectorstore(demo=True)
    retriever = vs.as_retriever(search_kwargs={"k": 2})
    docs = retriever.invoke("OAuth2 autenticacion")
    
    assert len(docs) > 0
    assert any("OAuth2" in d.page_content for d in docs)
    assert any(d.metadata.get("source") for d in docs)

def test_consultar_documentacion_tool(monkeypatch):
    """Valida la ejecución de la Tool con un índice de demostración explícito."""
    import src.kickoff_agent as modulo
    indice_demo = inicializar_vectorstore(demo=True)
    monkeypatch.setattr(modulo, "retriever", indice_demo.as_retriever(search_kwargs={"k": 4}))
    salida = consultar_documentacion_proyecto.invoke({"consulta": "presupuesto limite"})
    assert "Fuente:" in salida
    assert "12.000.000" in salida

def test_orquestador_ejecucion_mensajes():
    """Valida que el agente orquestador responda si hay API key configurada."""
    import os
    if not os.environ.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY").startswith("tu_clave"):
        pytest.skip("GROQ_API_KEY no configurada en este entorno (ej. CI sin Secret)")
    
    respuesta = agent_executor.invoke(
        {"messages": [("user", "Hola, preséntate brevemente y di qué rol tienes.")]},
        config={"configurable": {"thread_id": "test_thread_basico"}}
    )
    mensajes = respuesta.get("messages", [])
    assert len(mensajes) >= 2
    ultimo_mensaje = mensajes[-1].content
    assert len(ultimo_mensaje) > 0

def test_herramienta_escritura_informe(tmp_path):
    """Valida que la tool de escritura persista archivos correctamente en output/."""
    from src.kickoff_agent import guardar_informe_kickoff, OUTPUT_DIR
    nombre = "test_informe_salida.md"
    contenido = "# Acta de Prueba\nVAN positivo y viable."
    resultado = guardar_informe_kickoff.invoke({
        "nombre_archivo": nombre,
        "contenido_markdown": contenido,
        "formato": "md"
    })
    
    assert "Informe guardado exitosamente" in resultado
    archivo_creado = OUTPUT_DIR / nombre
    assert archivo_creado.exists()
    assert "VAN positivo" in archivo_creado.read_text(encoding="utf-8")
    # Limpiar archivo de prueba
    if archivo_creado.exists():
        archivo_creado.unlink()


def test_exportacion_multiformato_docx_pdf():
    """Valida la generación de documentos ejecutivos en formato Word (.docx) y PDF."""
    from src.kickoff_agent import guardar_informe_kickoff, OUTPUT_DIR
    from src.exporters import exportar_informe_multiformato
    
    nombre_base = "test_evaluacion_ejecutiva"
    contenido = (
        "# Evaluación Estratégica de Proyecto TI\n\n"
        "## 1. Requerimientos Funcionales\n"
        "- **HU-01:** Autenticación OAuth2 para administradores.\n"
        "- **HU-02:** Exportación de reportes ejecutivos en Word y PDF.\n\n"
        "## 2. Viabilidad Financiera\n"
        "| Métrica | Valor | Estado |\n"
        "| :--- | :--- | :--- |\n"
        "| Inversión | $12.000.000 CLP | Aprobado |\n"
        "| VAN (10%) | +$881.292 CLP | Viable |\n"
        "| TIR | 13.9% | Rentable |\n\n"
        "## 3. Dictamen\n"
        "Proyecto técnica y financieramente aprobado."
    )
    
    resultado = exportar_informe_multiformato(
        contenido_markdown=contenido,
        nombre_base=nombre_base,
        directorio_salida=OUTPUT_DIR,
        formato="todos"
    )
    
    archivos = resultado["archivos"]
    assert "md" in archivos
    ruta_md = Path(archivos["md"])
    assert ruta_md.exists()
    ruta_md.unlink(missing_ok=True)
    
    # Si las librerías docx/reportlab están instaladas en el entorno, verificar creación y tamaño
    if "docx" in archivos:
        ruta_docx = Path(archivos["docx"])
        assert ruta_docx.exists()
        assert ruta_docx.stat().st_size > 0
        ruta_docx.unlink(missing_ok=True)
        
    if "pdf" in archivos:
        ruta_pdf = Path(archivos["pdf"])
        assert ruta_pdf.exists()
        assert ruta_pdf.stat().st_size > 0
        ruta_pdf.unlink(missing_ok=True)

def test_continuidad_memoria_corto_plazo():
    """Valida que el MemorySaver mantenga el hilo de conversación entre turnos."""
    import os
    if not os.environ.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY").startswith("tu_clave"):
        pytest.skip("GROQ_API_KEY no configurada en este entorno")
        
    thread_config = {"configurable": {"thread_id": "test_memoria_turnos"}}
    
    # Turno 1: Definir un dato clave en la conversación
    agent_executor.invoke(
        {"messages": [("user", "El nombre clave del proyecto confidencial es 'Operación Cóndor 2026'.")]},
        config=thread_config
    )
    
    # Turno 2: Preguntar por el dato sin repetirlo
    res_turno_2 = agent_executor.invoke(
        {"messages": [("user", "¿Cuál es el nombre clave del proyecto que te acabo de decir?")]},
        config=thread_config
    )
    
    respuesta_2 = res_turno_2["messages"][-1].content
    assert "Cóndor" in respuesta_2 or "Condor" in respuesta_2

def test_operaciones_aritmeticas_basicas():
    """Valida las tools aritméticas modulares (estilo canónico Clase 3.1)."""
    assert sumar.invoke({"a": 15.0, "b": 25.0}) == 40.0
    assert restar.invoke({"a": 100.0, "b": 35.0}) == 65.0
    assert multiplicar.invoke({"a": 6.0, "b": 7.0}) == 42.0
    assert dividir.invoke({"a": 50.0, "b": 2.0}) == 25.0
    assert "Error: no se puede dividir entre cero" in str(dividir.invoke({"a": 10.0, "b": 0.0}))
