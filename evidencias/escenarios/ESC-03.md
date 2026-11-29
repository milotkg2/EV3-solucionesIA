# ESC-03 — Direccion incompleta (M03)

- **Fecha de ejecucion:** 2026-11-28 01:39
- **Motor LLM:** groq `openai/gpt-oss-120b`
- **Tipo de flujo:** diagnostico
- **Latencia:** tracking 0.009 s · rag 2.457 s · planner 0.003 s · LLM 18.301 s · total 20.77 s
- **Resultado esperado:** Validar direccion con el cliente en 48 horas, sin compensacion, RTO si no responde.

## 1. Consulta del usuario

> Que hacemos con el envio LR-2026-006123? El transportista dice que no encuentra la direccion.

## 2. Hechos calculados por la herramienta de tracking (sin LLM)

| Campo | Valor |
|---|---|
| Retailer / servicio | ZapatoExpress / ND |
| Fecha promesa / entrega real | 2026-09-18 / pendiente |
| Estado / intentos | DIRECCION_OBSERVADA / 1 |
| Motivo | M03 — Direccion incompleta o erronea |
| Responsable / computa SLA | Consumidor / Retailer / False |
| Dias de retraso / tramo | 5 / mas_de_72h_hasta_5_dias |
| Temporada / plazo extendido informado | ALTA / SI |

## 3. Consultas de recuperacion generadas por el agente

| Aspecto | Consulta |
|---|---|
| motivo | M03 Direccion incompleta o erronea responsabilidad computa SLA compensacion |
| intentos | regla de intentos de entrega intentos maximos plazo entre intentos Direccion incompleta o erronea devolucion al origen |
| accion | matriz de decision accion operativa retraso mas de 72 horas y hasta 5 dias causa atribuible |
| sla | exclusiones de responsabilidad no se computan como incumplimiento de SLA Direccion incompleta o erronea |
| temporada | protocolo de peaks temporada alta extension de plazo informado al consumidor condiciones ofrecidas fecha promesa exigible |
| normativa | plazo de entrega informado al consumidor condiciones ofrecidas deben respetarse modificacion unilateral reclamo SERNAC |

## 4. Fragmentos recuperados (RAG hibrido)

| Etiqueta | Aspecto | Documento — seccion | Fuente | Rank denso | Rank BM25 | RRF |
|---|---|---|---|---|---|---|
| F1 | motivo | CAT-OPS-007 — M03 — Direccion incompleta o erronea | interna | 1 | 1 | 0.0328 |
| F2 | intentos | SOP-OPS-014 — 4. Regla de intentos de entrega | interna | 1 | 1 | 0.0328 |
| F3 | accion | SOP-OPS-014 — 6. Matriz de decision de accion operativa | interna | 1 | 1 | 0.0328 |
| F4 | sla | SLA-COM-002 — 5. Exclusiones de responsabilidad | interna | 1 | 1 | 0.0328 |
| F5 | temporada | SLA-COM-002 — 6. Protocolo de peaks de demanda | interna | 1 | 1 | 0.0328 |
| F6 | normativa | EXT-NORM-002 — 2. Modificaciones relevantes para comercio electronico | externa | 2 | 2 | 0.0323 |
| F7 | accion | SOP-OPS-014 — 7. Escalamiento | interna | 3 | 3 | 0.0317 |
| F8 | temporada | EXT-NORM-002 — 4. Limite de uso en la solucion | externa | 2 | 3 | 0.0320 |

## 5. Respuesta del agente

## 1. Diagnóstico
- **Causa probable del retraso:** Dirección incompleta o errónea (motivo **M03**). El tracking indica “Dirección sin número ni departamento, no es posible ubicar el domicilio” [F1].  
- **Responsable:** Consumidor / Retailer (origen del dato) y **no computa para SLA** según los hechos verificados y la exclusión de responsabilidad para M03 [F4].  
- **Intentos de entrega restantes:** Según la regla de intentos para M03, se permiten **2 intentos de entrega** una vez validada la dirección; por lo tanto, quedan **2 intentos** pendientes [F2].

## 2. Acción operativa
1. **Contactar al consumidor** para validar la dirección (número y/o departamento) [F3][F1].  
2. **Esperar 48 h hábiles** a que el cliente responda.  
3. Si el cliente responde:  
   - Actualizar la dirección en el sistema.  
   - Reprogramar la entrega con prioridad alta y notificar al cliente la nueva fecha [F3].  
4. Si no hay respuesta en 48 h:  
   - Iniciar proceso de **devolución al origen** (RTO) y notificar al retailer el mismo día hábil [F2][F3].  

- **Nivel de escalamiento:** N1 – Mesa de Control, con plazo máximo de **4 horas hábiles** para registrar la excepción [F7].  
- **Compensación:** No corresponde compensación alguna (motivo M03, compensación no aplicable) [F1][F3].

## 3. Mensaje sugerido para el cliente
> Estimado/a cliente,  
> hemos detectado que la dirección de entrega está incompleta (falta número o departamento). Necesitamos que nos confirme los datos correctos para poder reprogramar su envío. Por favor, contáctenos a través del [canal de atención] dentro de las próximas 48 horas. De no recibir respuesta, procederemos a devolver el paquete al origen. Lamentamos los inconvenientes y agradecemos su colaboración.

## 4. Alertas
- **Riesgos contractuales / SLA:** No hay riesgo de incumplimiento de SLA porque el retraso está excluido por ser causa del consumidor (M03) [F4].  
- **Temporada alta:** El servicio ND **no admite extensión de plazo** en temporada alta, pero la extensión no es aplicable al caso (no se trata de SLA) [F5].  
- **Reclamo SERNAC:** No se ha generado reclamo formal; no hay alerta.  

**Sin alertas**.

## 5. Fuentes utilizadas
- **[F1]** CAT-OPS-007 – M03 – Dirección incompleta o errónea.  
- **[F2]** SOP-OPS-014 – Regla de intentos de entrega.  
- **[F3]** SOP-OPS-014 – Matriz de decisión de acción operativa.  
- **[F4]** SLA-COM-002 – Exclusiones de responsabilidad.  
- **[F5]** SLA-COM-002 – Protocolo de peaks de demanda.  
- **[F7]** SOP-OPS-014 – Escalamiento.

## 6. Verificacion de coherencia (6/6)

| Verificacion | Resultado |
|---|---|
| Incluye citas [F#] (objetivo O2) | Cumple |
| Incluye mensaje sugerido para el cliente | Cumple |
| Pide validar la direccion con el cliente | Cumple |
| Menciona el plazo de 48 horas | Cumple |
| Menciona devolucion al origen si no responde | Cumple |
| Indica que no corresponde compensacion | Cumple |
