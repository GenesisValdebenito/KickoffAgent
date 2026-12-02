# Fase 3: RAG con fuentes verificables

## Cambio de comportamiento
En el modo habitual, KickoffAgent comienza **sin documentos** y no introduce actas ni especificaciones ficticias. Los ejemplos anteriores se habilitan solo mediante la variable de entorno `KICKOFF_DEMO_MODE=true` **antes de iniciar el proceso**. No configure esta variable en producción.

Para analizar documentos reales, inicie `python src/kickoff_agent.py` y seleccione un archivo o cargue uno con `/cargar <ruta>`. La API no incorpora un endpoint de ingestión: los archivos deben cargarse en el proceso mediante la aplicación, antes de responder consultas documentales.

Las citas de la herramienta RAG utilizan el nombre del archivo realmente recuperado y la página, cuando existe. No se generan números de página ficticios. Se eliminan fragmentos duplicados. Los documentos de demostración llevan la etiqueta `[DATOS DE DEMOSTRACIÓN]`.

**Importante:** una cita válida no prueba por sí sola que el contenido sea relevante. El prompt exige fundamentar cada afirmación y abstenerse cuando la fuente no respalda la respuesta, pero esa conducta todavía debe medirse con pruebas adversariales. La búsqueda semántica sin umbral explícito puede devolver fragmentos relacionados pero irrelevantes.

## Dataset de evaluación
`eval/dataset.json` contiene referencias sintéticas. Para ejecutar las pruebas de evaluación originales debe definir `KICKOFF_DEMO_MODE=true` antes del inicio del agente:
```bash
# PowerShell
$env:KICKOFF_DEMO_MODE="true"
python -m eval.run_evals --limite 5
```
Las evaluaciones documentales no deben ejecutarse contra documentos reales esperando las respuestas del dataset sintético. Los resultados anteriores de `eval/results.json` pertenecen al esquema de demostración y **no** demuestran exactitud con otros documentos.

## Comprobación
```bash
python -m pytest -v tests/
```
Pruebas agregadas en `tests/test_rag_grounding.py` verifican respuesta sin documentos, deduplicación, numeración de páginas, ausencia de páginas inventadas, etiqueta demo y colección vacía. Los tests existentes de RAG cargan explícitamente datos de demostración.

## Límites pendientes
- Evaluación de relevancia de fragmentos y umbrales calibrados con un dataset real.
- Índices persistentes por proyecto y control de acceso multiusuario.
- Sanitización de archivos, límites de tamaño y protección contra documentos hostiles.
- Métricas de cobertura de citas y contradicción factual.
- Separar recuperación y generación para imponer grounding también mediante lógica determinista.
