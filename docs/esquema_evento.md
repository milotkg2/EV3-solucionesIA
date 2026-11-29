# Esquema del evento de observabilidad

Cada consulta del agente produce un evento JSON. Los eventos crudos se escriben en `data/observabilidad/crudo/` (fuera de git). Los resúmenes de corrida quedan en `data/observabilidad/resumenes/`.

## Campos

| Campo | Contenido |
|---|---|
| `evento_id` | Identificador único de la consulta. |
| `timestamp_utc` | Momento de cierre del evento. |
| `corrida_id` | Identificador de la batería (`src.evaluar`) o vacío en uso interactivo. |
| `origen` | `agente`, `evaluar` o `streamlit`. |
| `escenario_id` | Por ejemplo `ESC-02`, solo en la batería. |
| `repeticion` | Número de repetición cuando se mide consistencia. |
| `consulta_resumen` | Hasta 160 caracteres de la pregunta. No se guarda el prompt completo. |
| `codigo_envio` | Código detectado, si existe. |
| `tipo` | `diagnostico`, `politicas`, `envio_no_encontrado` o `error`. |
| `proveedor_llm` / `modelo` | Motor usado en esa corrida. |
| `etapas` | Segundos de `tracking`, `rag`, `planner`, `llm` y `total`. |
| `recursos` | RSS inicial/final/delta en MiB y CPU del proceso. |
| `rag` | Cantidad de consultas y fragmentos, más la lista de aspectos. |
| `llm` | Si hubo llamada, reintentos y tokens cuando el proveedor los entregue. |
| `error` | Mensaje técnico si el tipo es `error`. |
| `es_control_sin_llm` | `true` en `envio_no_encontrado`: es un control correcto, no un fallo. |
| `verificaciones` | Detalle ok/total de la batería automática. |
| `precision` | `ok / total` de esas verificaciones, o `null` fuera de la batería. |

## Qué no se persiste

- Prompt de sistema ni prompt de usuario.
- Respuesta completa del modelo.
- Claves de API ni contenido de `.env`.
- Turnos completos de la memoria de sesión.

## Cómo se genera

1. `responder()` mide cada etapa y arma el evento.
2. Si el origen no es `evaluar`, el evento se escribe al terminar la consulta.
3. Si el origen es `evaluar`, primero se anexan las verificaciones y después se escribe una sola línea JSONL.
4. Al cerrar la batería se genera `resumen_<corrida_id>.json` con precisión, consistencia, tasa de error, latencias por etapa y recursos por escenario. El dashboard Streamlit (`src/pages/1_Observabilidad.py`) lee esos resumenes y, si existen, los eventos crudos.

## Ejemplo mínimo

```json
{
  "evento_id": "a1b2c3...",
  "timestamp_utc": "2026-11-28T03:10:00+00:00",
  "origen": "evaluar",
  "escenario_id": "ESC-07",
  "tipo": "envio_no_encontrado",
  "consulta_resumen": "El cliente del envio LR-2026-999999 esta molesto...",
  "codigo_envio": "LR-2026-999999",
  "etapas": {
    "tracking_s": 0.012,
    "rag_s": 0.0,
    "planner_s": 0.0,
    "llm_s": 0.0,
    "total_s": 0.012
  },
  "llm": { "llamado": false, "reintentos": 0 },
  "es_control_sin_llm": true,
  "precision": 1.0
}
```
