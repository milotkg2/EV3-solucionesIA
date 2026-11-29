# Capturas del dashboard EV3

Corrida de referencia: `20261128T043226Z-783c810c` (3 repeticiones × 7 escenarios).

## Figuras para el informe (recomendadas)

Generadas desde el resumen JSON (legibles en Word/PDF):

| Archivo | Figura |
|---|---|
| `fig01_kpis_filtro.png` | KPIs globales |
| `fig02_latencia_etapas.png` | Latencia por etapa |
| `fig03_precision_consistencia.png` | Precisión y consistencia |
| `fig04_fallos_verificacion.png` | Fallos de verificación |

Regenerar:

```bash
py -3 scripts/generar_capturas_informe.py
```

## Capturas de la UI Streamlit

Prefijo `ui_*.png`: pantallas reales de `src/pages/1_Observabilidad.py` (útil como evidencia de que el dashboard existe). El viewport del navegador puede recortar columnas; para el cuerpo del informe preferí las `fig0*.png`.
