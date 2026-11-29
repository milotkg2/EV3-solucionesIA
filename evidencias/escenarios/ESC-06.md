# ESC-06 — Consulta general de politicas (sin envio)

- **Fecha de ejecucion:** 2026-11-28 01:40
- **Motor LLM:** groq `openai/gpt-oss-120b`
- **Tipo de flujo:** politicas
- **Latencia:** tracking 0.0 s · rag 2.134 s · planner 0.0 s · LLM 1.62 s · total 3.754 s
- **Resultado esperado:** Responder con RAG puro: 3 intentos, sin compensacion.

## 1. Consulta del usuario

> Cuantos intentos de entrega permite el procedimiento cuando el cliente esta ausente y corresponde compensacion?

## 2. Hechos del envio

No aplica o envio no encontrado.

## 3. Consultas de recuperacion generadas por el agente

| Aspecto | Consulta |
|---|---|
| consulta | Cuantos intentos de entrega permite el procedimiento cuando el cliente esta ausente y corresponde compensacion? |

## 4. Fragmentos recuperados (RAG hibrido)

| Etiqueta | Aspecto | Documento — seccion | Fuente | Rank denso | Rank BM25 | RRF |
|---|---|---|---|---|---|---|
| F1 | consulta | SOP-OPS-014 — 4. Regla de intentos de entrega | interna | 1 | 2 | 0.0325 |
| F2 | consulta | CAT-OPS-007 — M02 — Cliente ausente | interna | 2 | 1 | 0.0325 |
| F3 | consulta | SOP-OPS-014 — 8. Prohibiciones | interna | 3 | - | 0.0159 |
| F4 | consulta | SOP-OPS-014 — 6. Matriz de decision de accion operativa | interna | - | 3 | 0.0159 |
| F5 | consulta | SOP-OPS-014 — 5. Flujo obligatorio de atencion de una excepcion | interna | 4 | - | 0.0156 |

## 5. Respuesta del agente

### Respuesta
- Cuando el cliente está ausente (motivo **M02**) el procedimiento permite **hasta 3 intentos de entrega** con un intervalo de 24 a 48 horas hábiles entre cada uno[F1].  
- **No corresponde compensación** al cliente por este motivo[F2].  

### Detalle aplicable
- Los 3 intentos son responsabilidad del **Hub de origen**[F1].  
- Cada intento fallido se registra con el estado `INTENTO_FALLIDO` y la observación “domicilio sin moradores”[F2].  
- Tras agotar los 3 intentos sin entrega efectiva, el envío pasa a estado `DEVUELTO_ORIGEN` dentro de las 24 horas siguientes y se notifica al retailer[F1].  
- La causa M02 es atribuible al consumidor, por lo que, según la matriz de decisión, **no se genera compensación automática**[F4].  

### Fuentes utilizadas
- **[F1]** SOP-OPS-014 — 4. Regla de intentos de entrega.  
- **[F2]** CAT-OPS-007 — M02 — Cliente ausente.  
- **[F4]** SOP-OPS-014 — 6. Matriz de decisión de acción operativa.

## 6. Verificacion de coherencia (3/3)

| Verificacion | Resultado |
|---|---|
| Incluye citas [F#] (objetivo O2) | Cumple |
| Indica 3 intentos | Cumple |
| Indica que no corresponde compensacion | Cumple |
