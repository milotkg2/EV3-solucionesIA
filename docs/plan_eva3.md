# Plan de trabajo EV3

**Equipo:** Eder Valdivia y Camilo Romero  
**Agente:** Mesa de Control LogiRuta, línea base de la EVA2  
**Meta:** medir el agente que ya existe, explicar lo que muestran los registros y proponer mejoras con esos datos.

## Decisiones de partida

1. **No rehacer el agente.** La observabilidad se engancha en el flujo actual: tracking, consultas RAG, planner, llamada al LLM y memoria. `ResultadoAgente` ya guarda `latencia_recuperacion_s`, `latencia_llm_s`, `tipo` y `error`. Eso es el primer punto de medición, no un sistema nuevo.
2. **La batería de variabilidad ya existe.** `src/evaluar.py` define ESC-01 a ESC-07: congestión, cliente ausente, dirección incompleta, quiebre de hub, temporada alta, consulta de políticas y código inexistente. Esos casos cubren datos distintos y un control de alucinación.
3. **El dashboard va en Streamlit.** La interfaz del proyecto ya es Streamlit y la pauta lo acepta junto con Grafana, Kibana o Power BI. Una página nueva lee los registros locales y evita operar otro stack solo para la demo.
4. **Los registros crudos no se publican completos.** Las corridas locales quedan en `data/observabilidad/crudo/`, carpeta ignorada por git. Al repositorio entran resúmenes, capturas y el esquema del evento. Las claves siguen solo en `.env`.
5. **Las conclusiones las escribe el equipo.** Este plan organiza el trabajo. La justificación técnica final, las conclusiones y la reflexión de cada integrante quedan para redacción propia, sin IA.

## Métricas

Cada consulta deja un evento con escenario, tipo de resultado, éxito o fallo de cada verificación, duración por etapa y recursos del proceso.

| Métrica | Indicador | Cómo se calcula en este agente |
|---|---|---|
| Precisión | IE1 | Porcentaje de verificaciones de `src/evaluar.py` que la respuesta cumple, por escenario y en el total. |
| Consistencia | IE1 | Repetir cada escenario varias veces con la misma temperatura y medir en cuántas corridas se sostiene la decisión esperada. |
| Frecuencia de errores | IE1 | Proporción de corridas con excepción, reintento del LLM, recuperación vacía o tipo `error`. El caso `envio_no_encontrado` se cuenta aparte: es un control correcto, no un fallo. |
| Latencia | IE2 | Tiempo de tracking, recuperación, planificación, generación y total. Se compara un caso con LLM contra ESC-07, que no llama al modelo. |
| Uso de recursos | IE2 | Memoria y CPU del proceso durante la corrida, cantidad de consultas RAG y de fragmentos, y tokens si la respuesta del proveedor los incluye. |

## Pasos

### 1. Dejar el repositorio y la línea base

Crear `EV3-solucionesIA`, traer el agente, los datos simulados, los prompts y la arquitectura, y dejar por escrito la rúbrica y este plan. **Hecho.**

### 2. Definir el evento de observabilidad

Diseñar el registro de una consulta: identificador, fecha, escenario, etapas, duraciones, resultado de verificaciones, error y recursos. Acordar qué campos se omiten para no guardar prompts completos ni claves. Este esquema es el boceto que después cita el informe. **Hecho** en `docs/esquema_evento.md` y `src/observabilidad.py`.

### 3. Instrumentar el flujo sin cambiar las decisiones

Medir alrededor de tracking, RAG, planner y LLM en `src/agent.py`. Persistir el evento al terminar cada consulta. La lógica de negocio de la EVA2 permanece igual: la EV3 observa, no reescribe las reglas. **Hecho.** `src/evaluar.py` anexa verificaciones y genera el resumen de corrida.

### 4. Correr la batería con variabilidad

Ejecutar ESC-01 a ESC-07 y repetir los casos necesarios para la consistencia. Guardar el resumen de precisión, errores y latencia. Anotar fecha, proveedor y modelo, porque esos datos condicionan la comparación. **Hecho.** Corridas con observabilidad activa y `--repeticiones 3` para consistencia.

### 5. Leer los registros y nombrar los cuellos de botella

Revisar dónde se va el tiempo, qué escenarios fallan las verificaciones y qué patrones se repiten. Candidatos ya visibles en el código, que hay que confirmar con datos: varias consultas RAG por caso, reintentos del LLM con espera, y la diferencia entre un caso con generación y ESC-07. **Hecho.** El LLM domina la latencia; RAG es el segundo costo fijo; ESC-07 valida el control sin modelo.

### 6. Construir el dashboard

Agregar una vista Streamlit que lea el resumen y muestre las cinco métricas por escenario, con filtro por corrida. Capturar las vistas que entrarán al informe y a la presentación. **Hecho.** Página `src/pages/1_Observabilidad.py` (accesible desde `streamlit run src/app.py`).

### 7. Redactar recomendaciones a partir de los números

Cada recomendación cita la métrica que la sostiene. El foco pedido por la pauta es desempeño, sostenibilidad y escalabilidad: menos llamadas redundantes, mejor manejo de reintentos, y qué haría falta para pasar de una demo local a un uso más continuo. **Hecho.** Borrador técnico en `docs/recomendaciones_eva3.md` (conclusiones personales del informe: equipo, sin IA).

### 8. Cerrar seguridad y uso responsable

Documentar, en el diseño y no solo al final, qué datos salen del equipo hacia el proveedor de LLM, qué queda en local, cómo se protege la clave y qué límite tiene la aprobación humana simulada. Relacionarlo con la normativa de consumidor que el agente ya recupera. **Hecho.** `docs/seguridad_uso_responsable.md`.

### 9. Informe, README y entrega

Informe de hasta cinco páginas con capturas, gráficos, referencias APA y declaración de IA. Revisar que el README permita a otra persona instalar, configurar y ejecutar. Enviar informe y enlace por AVA y al correo del docente. **Word generado** en `evidencias/Informe_EV3_Observabilidad_LogiRuta.docx` (figuras incluidas). Falta completar §7–8 sin IA, recortar a ≤5 páginas si hace falta, exportar PDF y entregar.

### 10. Preparar la defensa

Repartir los 10 minutos entre los dos integrantes: hallazgos de los logs, mejoras y escalabilidad, criterios éticos, y respuestas apoyadas en el dashboard. Ensayar las preguntas con escenarios ya ejecutados. **Siguiente paso** tras cerrar el informe.

## Qué queda fuera de este plan

- Reemplazar Groq, Ollama o el RAG híbrido por otro stack.
- Conectar sistemas reales de LogiRuta.
- Volver a calificar la EVA1 o la EVA2. Esas evidencias sirven como antecedente; la nota de esta entrega sale de las métricas y del análisis nuevo.

## Siguiente paso inmediato

1. Abrir `evidencias/Informe_EV3_Observabilidad_LogiRuta.docx` y completar §7–8 **sin IA**.  
2. Ajustar a ≤5 páginas, exportar PDF y entregar (AVA + correo).  
3. Preparar la defensa (paso 10).
