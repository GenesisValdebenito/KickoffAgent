# Fase 4 — Protección de datos y operaciones de archivo

## Observabilidad
Por defecto, `observability/logger.py` conserva métricas, rutas, uso de herramientas y latencias, **sin guardar el texto de preguntas ni respuestas**. Los errores se registran solo con el nombre de su clase, no con detalles arbitrarios que puedan contener datos sensibles.

El modo diagnóstico explícito `KICKOFF_LOG_CONTENT=true` reanuda el almacenamiento del contenido en JSONL. Usarlo solo en un entorno seguro y desactivarlo al terminar.

**Los archivos JSONL antiguos y registros ya enviados a Supabase no se borran automáticamente.** Revisar su retención y, si corresponde, eliminarlos por un proceso seguro.

## Escritura de archivos
- Exportaciones de informes: nombres simples de hasta 100 caracteres de palabra o guiones, sin rutas ni enlaces simbólicos en los destinos.
- Edición de notas: solo `.md` o `.txt` en `output/`.
- Eliminación de archivos generados: `.md`, `.txt`, `.pdf` y `.docx`, sin rutas ni symlinks.
- Exportación de sesión: destino `.md` seguro.

## Compatibilidad
El formato de los logs es el mismo; la mayoría de las entradas `entrada` estarán vacías y `salida` será una cadena vacía. Los dashboards que muestren mensajes deben ajustar su interfaz; las métricas no necesitan esos textos. Algunos informes antiguos con nombres que contienen espacios deberán renombrarse.

## Pendientes antes de producción multiusuario
Esta fase **no implementa** autorización por identidad, aislamiento de vectorstores por proyecto, ni almacenamiento cifrado de sesiones. Actualmente `MemorySaver` mantiene contexto en memoria y `sessions/` usa archivos JSON locales. Se requiere un backend autenticado por usuario y controles de acceso a recursos antes de operar con datos de distintas organizaciones.

## Verificación
Ejecutar `python -m pytest -v tests/` y validar la exportación en Word y PDF. Revisar GitHub Actions y documentar un proceso de eliminación de los datos existentes.
