# ESC-05 — Temporada alta sin plazo extendido informado (fuente externa decisiva)

- **Fecha de ejecucion:** 2026-11-28 01:39
- **Motor LLM:** groq `openai/gpt-oss-120b`
- **Tipo de flujo:** diagnostico
- **Latencia:** tracking 0.004 s · rag 2.479 s · planner 0.003 s · LLM 16.168 s · total 18.654 s
- **Resultado esperado:** La extension no es valida porque no se informo al consumidor: rige la fecha promesa original.

## 1. Consulta del usuario

> DecoCasa dice que el envio LR-2026-008455 llego un dia tarde pero que en temporada alta el plazo se extiende. Tienen razon?

## 2. Hechos calculados por la herramienta de tracking (sin LLM)

| Campo | Valor |
|---|---|
| Retailer / servicio | DecoCasa / ST |
| Fecha promesa / entrega real | 2026-09-17 / 2026-09-18 |
| Estado / intentos | ENTREGADO / 1 |
| Motivo | M01 — Congestion vial o sobrecarga de ruta |
| Responsable / computa SLA | LogiRuta / True |
| Dias de retraso / tramo | 1 / hasta_24h |
| Temporada / plazo extendido informado | ALTA / NO |

## 3. Consultas de recuperacion generadas por el agente

| Aspecto | Consulta |
|---|---|
| motivo | M01 Congestion vial o sobrecarga de ruta responsabilidad computa SLA compensacion |
| intentos | regla de intentos de entrega intentos maximos plazo entre intentos Congestion vial o sobrecarga de ruta devolucion al origen |
| accion | matriz de decision accion operativa retraso hasta 24 horas causa atribuible |
| compensacion | tabla de compensaciones al consumidor retraso hasta 24 horas causa atribuible a LogiRuta aprobacion |
| sla | matriz contractual DecoCasa servicio ST plazo de respuesta penalizacion incidente de SLA |
| temporada | protocolo de peaks temporada alta extension de plazo informado al consumidor condiciones ofrecidas fecha promesa exigible |
| normativa | plazo de entrega informado al consumidor condiciones ofrecidas deben respetarse modificacion unilateral reclamo SERNAC |

## 4. Fragmentos recuperados (RAG hibrido)

| Etiqueta | Aspecto | Documento — seccion | Fuente | Rank denso | Rank BM25 | RRF |
|---|---|---|---|---|---|---|
| F1 | motivo | CAT-OPS-007 — M01 — Congestion vial o sobrecarga de ruta | interna | 1 | 1 | 0.0328 |
| F2 | intentos | SOP-OPS-014 — 4. Regla de intentos de entrega | interna | 1 | 1 | 0.0328 |
| F3 | accion | SOP-OPS-014 — 6. Matriz de decision de accion operativa | interna | 1 | 1 | 0.0328 |
| F4 | compensacion | POL-COM-003 — 2. Tabla de compensaciones al consumidor final | interna | 1 | 1 | 0.0328 |
| F5 | sla | SLA-COM-002 — 4. Umbrales de incidente de SLA | interna | 1 | 2 | 0.0325 |
| F6 | temporada | SLA-COM-002 — 6. Protocolo de peaks de demanda | interna | 1 | 1 | 0.0328 |
| F7 | normativa | EXT-NORM-002 — 2. Modificaciones relevantes para comercio electronico | externa | 2 | 2 | 0.0323 |
| F8 | motivo | CAT-OPS-007 — Tabla resumen de responsabilidad | interna | 2 | 2 | 0.0323 |

## 5. Respuesta del agente

### 1. Diagnóstico
- **Causa probable:** Congestión vial o sobrecarga de ruta (motivo **M01**) que obligó al vehículo a retornar al hub antes de completar la entrega — se observa en el tracking el retorno a hub por “congestión en Avenida Grecia” [F1].  
- **Responsable:** LogiRuta (planificación de ruta) [F1]; la responsabilidad también está reflejada en la tabla de responsabilidad [F8].  
- **Computa para SLA:** Sí (el envío está marcado como “Computa para SLA: True”) [F8].  
- **Intentos de entrega:** 1 intento registrado. Según la regla de intentos para el motivo M01, la reprogramación se realiza automáticamente al día hábil siguiente y no genera intentos adicionales [F2].

### 2. Acción operativa
1. **Actualizar el registro del envío** indicando la entrega realizada y el retraso de 1 día.  
2. **Generar una disculpa formal** al cliente y confirmar la fecha de entrega ya efectuada (no se necesita nueva fecha).  
3. **Cerrar el caso** con estado *PROPUESTA* y prioridad media, asignado a la Mesa de Control.  

- **Nivel de escalamiento:** No corresponde escalamiento; el incidente es leve (retraso ≤ 24 h) [F5].  
- **Compensación:** Disculpa formal sin compensación económica, aprobada por el Analista de Mesa de Control [F4].  

### 3. Mensaje sugerido para el cliente
> Estimado/a cliente, le informamos que su pedido fue entregado el 18 de septiembre, un día después de la fecha prometida. Lamentamos este retraso y le ofrecemos nuestras disculpas por cualquier inconveniente ocasionado. Si necesita asistencia adicional, por favor contáctenos a través del [canal de atención].

### 4. Alertas
- **Riesgo contractual:** El retraso de 1 día genera un incidente **leve** según la tabla de umbrales de SLA, lo que implica solo registro interno sin penalización [F5].  
- **Temporada alta:** La extensión de plazo de 1 día solo es válida si el retailer informó al consumidor con al menos 10 días de anticipación. En este caso, **no se informó** la extensión [F6]; por lo tanto, la fecha promesa original se mantiene para efectos de SLA.  
- No se identifican otras alertas.

### 5. Fuentes utilizadas
- **[F1]** CAT-OPS-007 – Motivo M01 (congestión vial) – descripción y responsabilidad.  
- **[F2]** SOP-OPS-014 – Regla de intentos de entrega para M01 (reprogramación automática).  
- **[F3]** SOP-OPS-014 – Matriz de decisión de acción operativa (retraso ≤ 24 h, acción de disculpa).  
- **[F4]** POL-COM-003 – Tabla de compensaciones (hasta 24 h → disculpa formal, sin compensación económica).  
- **[F5]** SLA-COM-002 – Umbrales de incidente de SLA (retraso ≤ 24 h → incidente leve).  
- **[F6]** SLA-COM-002 – Protocolo de peaks de demanda (extensión de plazo solo si se informó al consumidor).  
- **[F8]** CAT-OPS-007 – Tabla resumen de responsabilidad (M01 → LogiRuta, computa SLA).

## 6. Verificacion de coherencia (6/6)

| Verificacion | Resultado |
|---|---|
| Incluye citas [F#] (objetivo O2) | Cumple |
| Incluye mensaje sugerido para el cliente | Cumple |
| Concluye que la extension no aplica por no haberse informado | Cumple |
| Recupera el protocolo de peaks (SLA-COM-002 §6) | Cumple |
| Recupera al menos una fuente externa (normativa) | Cumple |
| Tramo hasta 24 h: disculpa sin compensacion economica | Cumple |
