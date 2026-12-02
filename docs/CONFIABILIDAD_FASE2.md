# Fase 2 - Confiabilidad y validaciones

Esta rama se construye sobre `fix/security-hardening-phase1`, no sobre `main`. **Revisar y fusionar primero la fase 1.** El PR de fase 2 debe apuntar a la rama de fase 1 hasta que se integre.

## Cambios
- La calculadora financiera rechaza inversión inicial no positiva, flujos vacíos, números NaN/infinito y tasas de descuento <= -1. Ya no transforma inversiones negativas en positivas silenciosamente.
- La TIR no finita se informa como `No calculable`.
- Se conserva `pri_estimado` (períodos completos) y se agrega `pri_fraccionario` (períodos decimales, sin descuento), con `null` cuando la inversión no se recupera.
- FastAPI limita el tamaño y formato de `pregunta`/`thread_id`, limita paginación y el máximo de casos por solicitud de evaluación, y responde con errores genéricos ante fallas del proveedor del agente.
- Pruebas para condiciones límite financieras, límites de entradas y no filtración de mensajes internos.

## Riesgos y compatibilidad
- Los clientes que enviaban inversiones negativas o tasas <= -100% deberán corregir sus datos.
- `pri_estimado` se mantiene por compatibilidad con informes; `pri_fraccionario` permite informes más precisos.
- El endpoint `/eval` continúa siendo síncrono; se recomienda mover las evaluaciones de larga duración a un job controlado.
- La recuperación RAG sigue usando documentos de demostración cuando no hay documentos: no se ha modificado todavía por compatibilidad con los tests existentes. Antes de producción, separar expresamente modo demo y modo real para evitar referencias ficticias.

## Verificación
Ejecutar `python -m pytest -v tests/` y revisar el workflow de GitHub Actions. La revisión estática del código no sustituye la prueba en ejecución.
