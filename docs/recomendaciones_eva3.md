# Recomendaciones EV3 (desempeño, sostenibilidad y escalabilidad)

**Corrida de referencia:** `20261128T043226Z-783c810c`  
**Proveedor / modelo:** Groq · `openai/gpt-oss-120b`  
**Condiciones:** 7 escenarios × 3 repeticiones (21 eventos), temperatura 0.1  

Este documento es material técnico para el informe y la defensa (IE6 / IE7). Las conclusiones finales y la reflexión personal de cada integrante se redactan por el equipo, sin IA.

## Hallazgos que sostienen las recomendaciones

| Hallazgo | Evidencia |
|---|---|
| Precisión alta, con una inconsistencia acotada | Precisión global **0.9905**. Consistencia global **0.9524**. ESC-02 bajó a **0.6667** (1 de 3 repeticiones falló el check de “no corresponde compensación”). |
| Cero fallos operativos del LLM en la batería | Tasa de error **0.0**. Reintentos LLM totales **0**. |
| El LLM domina el tiempo | Latencia media total **8.87 s**: LLM **6.71 s** (~76 %), RAG **2.16 s** (~24 %), tracking/planner ≈ **0**. |
| Alta variabilidad de generación | LLM entre **3.7 s** y **18.4 s**. ESC-03 media total **17.1 s** (LLM **14.6 s**). |
| RAG es el segundo costo fijo | En diagnósticos, **6–7 consultas** por aspecto y ~**2.6 s** de RAG. ESC-06 (políticas, 1 consulta) aún paga ~**2.1 s** de recuperación. |
| El control sin LLM funciona | ESC-07: total ~**0.003 s**, `es_control_sin_llm=true`, precisión **1.0** en 3/3. |

## Recomendaciones

### R1 — Recortar o cachear consultas RAG redundantes

**Métrica:** RAG media **2.16 s**; diagnósticos con **6–7** búsquedas híbridas por consulta.  
**Problema:** Cada aspecto dispara recuperación densa + BM25. En uso continuo eso multiplica CPU local (Ollama embeddings) y latencia aunque el índice no cambie.  
**Propuesta:** (1) cachear resultados por `(aspecto, consulta_normalizada)` durante la sesión o la corrida; (2) fusionar aspectos solapados (`sla` + `motivo`) cuando el motivo ya fija la exclusión; (3) bajar `FRAGMENTOS_POR_ASPECTO` o el tope de aspectos en casos simples.  
**Esperado:** bajar la fracción RAG del total sin tocar la precisión medida en ESC-01..07.

### R2 — Acotar la cola y la varianza del LLM

**Métrica:** LLM **6.71 s** de media, pico **18.4 s**; ESC-03/ESC-05 concentran el peor caso.  
**Problema:** La generación es el cuello de botella y no es estable entre repeticiones, aunque la temperatura sea 0.1.  
**Propuesta:** acotar `max_tokens` / longitud de salida; mantener plantillas cortas; para demo continua, valorar un modelo más chico en Ollama local cuando Groq satura; registrar tokens cuando el proveedor los entregue para correlacionar tamaño de prompt con latencia.  
**Esperado:** latencia media más predecible y menor costo por consulta en un uso sostenido.

### R3 — Endurecer el camino “sin LLM” y el planner antes de generar

**Métrica:** ESC-07 ~**0.003 s** vs ~**9 s** con generación; planner ~**0.002 s**.  
**Problema:** Hoy solo el envío inexistente evita el modelo. Casos ya resueltos por reglas (p. ej. M02 sin compensación + intento restante) aún pagan RAG + LLM.  
**Propuesta:** cuando el planner ya fija acción, compensación y responsable con hechos suficientes, devolver una respuesta plantilla citada y llamar al LLM solo para el “mensaje al cliente” o para revisión humana.  
**Esperado:** menos llamadas al proveedor y mejor sostenibilidad de cuota.

### R4 — Ajustar la evaluación de consistencia (falso negativo ESC-02)

**Métrica:** ESC-02 consistencia **0.6667**; en r2 el texto decía “No corresponde compensación” pero el markdown (`**…**`) partió el patrón `NO_COMPENSACION`.  
**Problema:** parte de la “inconsistencia” es del verificador, no de la decisión.  
**Propuesta:** normalizar la respuesta (quitar markdown, unificar acentos) antes del regex; o aceptar variantes con puntuación/énfasis.  
**Esperado:** consistencia reportada alineada con la decisión real del agente.

### R5 — De demo local a uso más continuo

**Métrica:** pausa de **15 s** entre escenarios por cuota; Δ RSS medio bajo (**3.53 MiB**) pero el primer diagnóstico puede subir ~**24 MiB** (carga de índice/modelo).  
**Problema:** la batería depende de cuota gratuita, Ollama local y un solo proceso Streamlit.  
**Propuesta para escalar sin reescribir el agente:** cola de consultas con límite de concurrencia; persistir observabilidad en un almacén rotativo (hoy JSONL diario); alertar si `tasa_error` o latencia p95 suben; mantener embeddings locales y enviar al LLM solo hechos + fragmentos, nunca la base completa.  
**Fuera de alcance EV3 (queda como horizonte):** conectar sistemas reales de LogiRuta.

## Cómo usar esto en el informe

1. Una tabla con las cinco métricas de la corrida de referencia (o captura del dashboard).  
2. Tres recomendaciones como máximo en el cuerpo (sugeridas: R1, R2, R3), cada una con la cifra que la justifica.  
3. R4 y R5 como nota de metodología / escalabilidad si sobra espacio.
