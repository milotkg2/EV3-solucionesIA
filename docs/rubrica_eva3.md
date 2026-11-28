# Rúbrica EV3 — observabilidad del agente LogiRuta

**Equipo:** Eder Valdivia y Camilo Romero  
**Fuente:** `EP1_ISY0101_estudiante.pdf` (Evaluación Parcial N°3)  
**Ponderación en el ramo:** 35%  
**Plazo de trabajo:** 3 semanas. La presentación es en la semana 17 y la entrega en la semana 18.  
**Modalidad:** en parejas. El encargo vale 60% de esta evaluación y la presentación 40%.

Esta matriz traduce la pauta a evidencia concreta sobre el agente ya construido. No es una calificación.

**Avance (28-11-2026):** esquema de evento, instrumentación por etapa y persistencia JSONL listos. Smoke test de ESC-07 con precisión 1.0 y sin llamada al LLM. Pendiente: corrida completa ESC-01–ESC-07, dashboard e informe.

## Qué debe existir al cerrar la entrega

- Al menos las métricas de precisión, consistencia, frecuencia de errores, latencia y uso de recursos, medidas en escenarios con datos distintos.
- Registros de ejecución examinados, con errores y cuellos de botella identificados.
- Un dashboard que muestre esas métricas. La pauta acepta Streamlit, Grafana, Kibana o Power BI.
- Un informe de máximo cinco páginas, con capturas, gráficos y referencias APA.
- Repositorio con código, README de ejecución, bocetos y evidencia de pruebas.
- Presentación de 20 minutos (10 de exposición y 10 de preguntas) con participación equilibrada.
- Declaración de las herramientas de IA usadas y para qué. Las conclusiones, las justificaciones técnicas y la reflexión de cada integrante se redactan sin apoyo de IA.

## Escala

| Nivel | Logro |
|---|---:|
| Muy buen desempeño | 100% |
| Buen desempeño | 80% |
| Desempeño aceptable | 60% |
| Desempeño incipiente | 30% |
| Desempeño no logrado | 0% |

## Encargo (60%)

| Indicador | Peso | Para llegar a muy buen desempeño | Evidencia que vamos a producir |
|---|---:|---|---|
| **IE1. Precisión, consistencia y frecuencia de errores** | 15% | Métricas precisas, pertinentes y capaces de comparar escenarios distintos. | Precisión contra las verificaciones de `src/evaluar.py` (ESC-01 a ESC-07). Consistencia al repetir el mismo escenario. Tasa de errores, reintentos y respuestas fallidas. |
| **IE2. Latencia y uso de recursos** | 10% | Latencia y recursos medidos con contexto, en escenarios variables. | Tiempo de tracking, RAG, planner y LLM. Recursos del proceso y, si el proveedor los entrega, tokens. Separar el caso sin LLM (`ESC-07`) de los casos con generación. |
| **IE3. Logs, errores y cuellos de botella** | 15% | Lectura profunda de logs y eventos, con el origen del problema. | Traza estructurada por consulta: etapa, duración, resultado y fallo. Hallazgos escritos a partir de esas trazas, no de una opinión general. |
| **IE4. Dashboard** | 10% | Dashboard completo, claro e interactivo, con todas las métricas clave. | Página Streamlit que lea los registros y muestre precisión, consistencia, errores, latencia y recursos por escenario. |
| **IE5. Informe técnico** | 10% | Informe claro, con evidencia visual y respaldo documental de las decisiones. | Documento de hasta cinco páginas: métricas, capturas, análisis, recomendaciones y referencias APA. |

## Presentación (40%)

| Indicador | Peso | Para llegar a muy buen desempeño | Cómo se prepara |
|---|---:|---|---|
| **IE6. Patrones, anomalías y mejoras** | 10% | Patrones y anomalías fundamentados, con mejoras ligadas a esos hallazgos. | Elegir dos o tres hallazgos del dashboard y explicar qué se corrigió o qué se propone cambiar. |
| **IE7. Desempeño, sostenibilidad y escalabilidad** | 10% | Rediseño o mejoras alineadas con sostener y escalar la solución. | Recomendaciones con el dato que las origina: por ejemplo, costo de las consultas RAG repetidas o la espera de reintento del LLM. |
| **IE8. Seguridad, ética, norma y privacidad** | 10% | Protocolos de uso responsable en el diseño, no solo una mención final. | Qué se registra, qué no sale del equipo, cómo se tratan claves y datos de cliente, y qué límite tiene un agente en un contexto productivo. |
| **IE9. Lenguaje técnico con evidencia** | 10% | Lenguaje preciso y ejemplos tomados de los datos observados. | Cada afirmación de la exposición apunta a una métrica, una captura o un escenario ejecutado. |

## Condiciones de uso de IA en esta evaluación

- La IA puede apoyar redacción general, búsqueda de referencias y diagramas.
- El equipo declara en el informe qué herramienta se usó y cómo.
- Todo texto generado se revisa y se valida contra el proyecto.
- Conclusiones, justificaciones técnicas y la reflexión personal de cada integrante se escriben sin IA.
- El uso se cita según la guía de Duoc: https://bibliotecas.duoc.cl/ia
