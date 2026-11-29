# ESC-01 — Retraso por congestion en temporada alta (M01)

- **Fecha de ejecucion:** 2026-11-28 01:38
- **Motor LLM:** groq `openai/gpt-oss-120b`
- **Tipo de flujo:** diagnostico
- **Latencia:** tracking 0.01 s · rag 2.513 s · planner 0.003 s · LLM 4.38 s · total 6.906 s
- **Resultado esperado:** Causa atribuible a LogiRuta con mas de 5 dias: escalamiento y compensacion mayor.

## 1. Consulta del usuario

> El cliente del envio LR-2026-004182 reclama que su pedido no ha llegado. Que le respondo y que corresponde hacer?

## 2. Hechos calculados por la herramienta de tracking (sin LLM)

| Campo | Valor |
|---|---|
| Retailer / servicio | TiendaNova / ND |
| Fecha promesa / entrega real | 2026-09-16 / pendiente |
| Estado / intentos | EN_RUTA / 0 |
| Motivo | M01 — Congestion vial o sobrecarga de ruta |
| Responsable / computa SLA | LogiRuta / True |
| Dias de retraso / tramo | 7 / mas_de_5_dias |
| Temporada / plazo extendido informado | ALTA / NO |

## 3. Consultas de recuperacion generadas por el agente

| Aspecto | Consulta |
|---|---|
| motivo | M01 Congestion vial o sobrecarga de ruta responsabilidad computa SLA compensacion |
| accion | matriz de decision accion operativa retraso mas de 5 dias causa atribuible |
| compensacion | tabla de compensaciones al consumidor retraso mas de 5 dias causa atribuible a LogiRuta aprobacion |
| sla | matriz contractual TiendaNova servicio ND plazo de respuesta penalizacion incidente de SLA |
| escalamiento | escalamiento nivel jefe de hub jefe de operaciones retraso mayor a 72 horas atribuible a LogiRuta |
| temporada | protocolo de peaks temporada alta extension de plazo informado al consumidor condiciones ofrecidas fecha promesa exigible |
| normativa | plazo de entrega informado al consumidor condiciones ofrecidas deben respetarse modificacion unilateral reclamo SERNAC |

## 4. Fragmentos recuperados (RAG hibrido)

| Etiqueta | Aspecto | Documento — seccion | Fuente | Rank denso | Rank BM25 | RRF |
|---|---|---|---|---|---|---|
| F1 | motivo | CAT-OPS-007 — M01 — Congestion vial o sobrecarga de ruta | interna | 1 | 1 | 0.0328 |
| F2 | accion | SOP-OPS-014 — 6. Matriz de decision de accion operativa | interna | 1 | 1 | 0.0328 |
| F3 | compensacion | POL-COM-003 — 2. Tabla de compensaciones al consumidor final | interna | 2 | 1 | 0.0325 |
| F4 | sla | SLA-COM-002 — 4. Umbrales de incidente de SLA | interna | 1 | 2 | 0.0325 |
| F5 | escalamiento | SOP-OPS-014 — 7. Escalamiento | interna | 1 | 1 | 0.0328 |
| F6 | temporada | SLA-COM-002 — 6. Protocolo de peaks de demanda | interna | 1 | 1 | 0.0328 |
| F7 | normativa | EXT-NORM-002 — 2. Modificaciones relevantes para comercio electronico | externa | 2 | 2 | 0.0323 |
| F8 | motivo | CAT-OPS-007 — Tabla resumen de responsabilidad | interna | 2 | 2 | 0.0323 |

## 5. Respuesta del agente

### 1. Diagnóstico
- **Causa probable:** Congestión vial o sobrecarga de ruta (motivo M01) que obligó al vehículo a retornar al hub sin intentar entrega [F1].  
- **Responsable:** LogiRuta, según el catálogo de responsabilidad para M01 [F8].  
- **Computa para SLA:** Sí, el motivo M01 está catalogado como “Computa SLA” [F8].  
- **Intentos de entrega:** 0 intentos registrados; la política de reintentos para M01 indica reprogramación automática al día hábil siguiente [F1] (no se menciona un límite de intentos, por lo que no se puede determinar cuántos quedan).

### 2. Acción operativa
1. **Reprogramar** la entrega con prioridad alta y generar una nueva ventana de entrega para el cliente [F2].  
2. **Registrar** incidente de SLA como “grave” (retraso > 72 h) [F4].  
3. **Escalar** el caso a **N3 – Jefe de Operaciones** (retraso > 72 h atribuible a LogiRuta) con plazo máximo de 24 h hábiles [F5].  
4. **Derivar** a **Gerencia Comercial (N4)** para la autorización de la compensación prevista (reposición o reembolso del producto + reembolso del despacho) [F3] [F5].  
5. **Comunicar** al retailer la situación y la nueva fecha estimada de entrega.  

- **Nivel de escalamiento:** N3 (Jefe de Operaciones) [F5]; posterior escalamiento a N4 (Gerencia Comercial) según el plan operativo.  
- **Compensación que corresponde:** Gestión de reposición o reembolso del producto con el retailer, más reembolso del despacho, **requiere aprobación de Gerencia Comercial** [F3].

### 3. Mensaje sugerido para el cliente
> Estimado cliente, lamentamos el retraso en la entrega de su pedido. Debido a una incidencia operativa, estamos reprogramando la entrega y le contactaremos a la brevedad con la nueva fecha estimada. Agradecemos su comprensión y quedamos atentos a cualquier consulta a través de nuestro [canal de atención].

### 4. Alertas
- **Riesgo contractual:** Incumplimiento de SLA (retraso > 72 h) genera incidente grave y puede conllevar penalizaciones contractuales [F4].  
- **Riesgo de reclamo SERNAC:** El cliente podría presentar reclamo formal ante SERNAC por incumplimiento de la fecha prometida [F7].  
- **Temporada alta:** El servicio ND **no admite extensión de plazo** y el retailer no informó extensión al consumidor, por lo que la fecha promesa original sigue vigente [F6].  

### 5. Fuentes utilizadas
- **[F1]** CAT‑OPS‑007 – Motivo M01 (congestión vial) – descripción, responsabilidad y compensación.  
- **[F2]** SOP‑OPS‑014 – Matriz de decisión de acción operativa.  
- **[F3]** POL‑COM‑003 – Tabla de compensaciones al consumidor final (tramo > 5 días).  
- **[F4]** SLA‑COM‑002 – Umbrales de incidente de SLA (grave > 72 h).  
- **[F5]** SOP‑OPS‑014 – Escalamiento (niveles N1‑N4).  
- **[F6]** SLA‑COM‑002 – Protocolo de peaks de demanda (servicios ND sin extensión).  
- **[F8]** CAT‑OPS‑007 – Tabla resumen de responsabilidad (M01, computa SLA, compensación posible).

## 6. Verificacion de coherencia (6/6)

| Verificacion | Resultado |
|---|---|
| Incluye citas [F#] (objetivo O2) | Cumple |
| Incluye mensaje sugerido para el cliente | Cumple |
| Atribuye la responsabilidad a LogiRuta | Cumple |
| Escala a Jefe de Operaciones o Gerencia | Cumple |
| Aplica compensacion del tramo (reembolso o reposicion) | Cumple |
| Recupera la politica de compensaciones POL-COM-003 | Cumple |
