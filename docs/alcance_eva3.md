# Alcance EV3 — observabilidad

La EV3 no reemplaza al agente de la Mesa de Control. Mide el flujo que ya existe y documenta hallazgos con evidencia reproducible.

## Dentro del alcance

- Instrumentar tracking, RAG, planner y LLM.
- Registrar eventos locales en JSONL.
- Calcular precisión, consistencia, frecuencia de errores, latencia y uso de recursos.
- Ejecutar ESC-01 a ESC-07, con repeticiones cuando se mida consistencia.
- Construir un dashboard Streamlit sobre esos registros.
- Proponer mejoras y criterios de uso responsable a partir de los datos.

## Fuera del alcance

- Conectar sistemas reales de LogiRuta.
- Cambiar el proveedor de embeddings o reescribir el RAG híbrido solo por la EV3.
- Publicar eventos crudos, prompts o claves en el repositorio.
