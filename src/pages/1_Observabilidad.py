"""Dashboard de observabilidad EV3.

Lee resumenes y eventos JSONL de data/observabilidad/ y muestra las cinco metricas
de la rubrica (precision, consistencia, errores, latencia, recursos) por escenario,
con filtro por corrida.

Se abre junto a la Mesa de Control: `streamlit run src/app.py` → pagina Observabilidad.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent.parent
if str(RAIZ_PROYECTO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROYECTO))

from src.observabilidad import listar_corridas, metricas_dashboard  # noqa: E402

st.set_page_config(page_title="Observabilidad EV3", page_icon="📊", layout="wide")


def _pct(valor: float | None) -> str:
    if valor is None:
        return "—"
    return f"{valor * 100:.1f}%"


def _seg(valor: float | None) -> str:
    if valor is None:
        return "—"
    return f"{valor:.2f} s"


def _tabla_escenarios(por_escenario: dict) -> pd.DataFrame:
    filas = []
    for escenario_id in sorted(por_escenario):
        fila = por_escenario[escenario_id]
        etapas = fila.get("latencia_media_etapas_s") or {}
        filas.append(
            {
                "Escenario": escenario_id,
                "n": fila.get("n"),
                "Precisión": fila.get("precision_media"),
                "Consistencia": fila.get("consistencia"),
                "Errores": fila.get("errores"),
                "Sin LLM": fila.get("controles_sin_llm"),
                "Total (s)": fila.get("latencia_media_total_s"),
                "Tracking (s)": etapas.get("tracking_s"),
                "RAG (s)": etapas.get("rag_s"),
                "Planner (s)": etapas.get("planner_s"),
                "LLM (s)": etapas.get("llm_s"),
                "Δ RSS (MiB)": fila.get("rss_mb_delta_medio"),
                "Reintentos LLM": fila.get("reintentos_llm"),
            }
        )
    return pd.DataFrame(filas)


def _fallos_verificacion(eventos: list[dict]) -> pd.DataFrame:
    filas = []
    for ev in eventos:
        detalle = (ev.get("verificaciones") or {}).get("detalle") or []
        for item in detalle:
            if item.get("cumple"):
                continue
            filas.append(
                {
                    "Escenario": ev.get("escenario_id"),
                    "Repetición": ev.get("repeticion"),
                    "Verificación fallida": item.get("verificacion"),
                    "Precisión evento": ev.get("precision"),
                    "Tipo": ev.get("tipo"),
                    "Total (s)": (ev.get("etapas") or {}).get("total_s"),
                }
            )
    return pd.DataFrame(filas)


st.title("Observabilidad · métricas EV3")
st.caption(
    "Precisión, consistencia, errores, latencia y recursos a partir de las corridas "
    "de `src.evaluar`. Los eventos crudos no se versionan; los resúmenes sí."
)

corridas = listar_corridas()
if not corridas:
    st.warning(
        "No hay corridas en `data/observabilidad/resumenes/`. "
        "Ejecutá primero `py -3 -m src.evaluar` o `py -3 -m src.evaluar --repeticiones 3`."
    )
    st.stop()

etiquetas = {
    c["corrida_id"]: (
        f"{c['corrida_id']} · {c.get('modelo') or '?'} · "
        f"{c.get('n_eventos') or '?'} eventos"
    )
    for c in corridas
}
ids = list(etiquetas)

with st.sidebar:
    st.header("Filtro de corrida")
    corrida_id = st.selectbox(
        "Corrida",
        options=ids,
        format_func=lambda cid: etiquetas[cid],
        help="Cada ejecución de la batería genera un corrida_id y un resumen.",
    )
    st.caption("La consistencia se calcula como la fracción de repeticiones con precisión 1.0.")

datos = metricas_dashboard(corrida_id)
por_escenario = datos.get("por_escenario") or {}

col_meta_1, col_meta_2, col_meta_3 = st.columns(3)
col_meta_1.markdown(f"**Proveedor:** `{datos.get('proveedor_llm') or '—'}`")
col_meta_2.markdown(f"**Modelo:** `{datos.get('modelo') or '—'}`")
col_meta_3.markdown(f"**Generado (UTC):** `{datos.get('generado_utc') or '—'}`")
if not datos.get("tiene_eventos_crudos"):
    st.info(
        "Solo hay resumen agregado: el detalle por evento y los fallos de verificación "
        "requieren el JSONL en `data/observabilidad/crudo/`."
    )

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Precisión", _pct(datos.get("precision_global")))
m2.metric("Consistencia", _pct(datos.get("consistencia_global")))
m3.metric("Tasa de error", _pct(datos.get("tasa_error")))
m4.metric("Latencia media", _seg(datos.get("latencia_media_total_s")))
recursos = datos.get("recursos_medios") or {}
delta_rss = recursos.get("rss_mb_delta")
m5.metric("Δ RSS medio", f"{delta_rss:.2f} MiB" if delta_rss is not None else "—")

st.caption(
    f"Eventos: **{datos.get('n_eventos', 0)}** · "
    f"Reintentos LLM: **{datos.get('reintentos_llm_total', 0)}** · "
    f"Corrida: `{corrida_id}`"
)

tabla = _tabla_escenarios(por_escenario)
if tabla.empty:
    st.warning("La corrida no tiene escenarios agregados.")
    st.stop()

pestana_resumen, pestana_latencia, pestana_recursos, pestana_fallos, pestana_eventos = st.tabs(
    [
        "Por escenario",
        "Latencia por etapa",
        "Recursos",
        "Fallos de verificación",
        "Eventos",
    ]
)

with pestana_resumen:
    st.subheader("Cinco métricas por escenario")
    vista = tabla.copy()
    for col in ("Precisión", "Consistencia"):
        vista[col] = vista[col].map(lambda v: None if pd.isna(v) else round(float(v), 4))
    st.dataframe(
        vista,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Precisión": st.column_config.ProgressColumn(
                "Precisión", min_value=0, max_value=1, format="%.2f"
            ),
            "Consistencia": st.column_config.ProgressColumn(
                "Consistencia", min_value=0, max_value=1, format="%.2f"
            ),
        },
    )
    chart_prec = tabla.set_index("Escenario")[["Precisión", "Consistencia"]].fillna(0)
    st.bar_chart(chart_prec, stack=False)

with pestana_latencia:
    st.subheader("Desglose de latencia (media por escenario)")
    st.caption(
        "Compará un caso con generación contra ESC-07 (control sin LLM). "
        "El cuello de botella habitual es la etapa LLM; RAG es el segundo costo fijo."
    )
    etapas = tabla.set_index("Escenario")[
        ["Tracking (s)", "RAG (s)", "Planner (s)", "LLM (s)"]
    ].fillna(0)
    st.bar_chart(etapas)
    medias = datos.get("latencia_media_etapas_s") or {}
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Tracking", _seg(medias.get("tracking_s")))
    c2.metric("RAG", _seg(medias.get("rag_s")))
    c3.metric("Planner", _seg(medias.get("planner_s")))
    c4.metric("LLM", _seg(medias.get("llm_s")))
    c5.metric("Total", _seg(medias.get("total_s")))

with pestana_recursos:
    st.subheader("Uso de recursos del proceso")
    chart_rss = tabla.set_index("Escenario")[["Δ RSS (MiB)"]].fillna(0)
    st.bar_chart(chart_rss)
    st.caption(
        f"CPU media del proceso (muestra puntual al cerrar el evento): "
        f"**{recursos.get('cpu_percent') if recursos.get('cpu_percent') is not None else '—'} %**. "
        "Los tokens del proveedor aparecen en el evento cuando el API los entrega."
    )
    st.dataframe(
        tabla[["Escenario", "Δ RSS (MiB)", "Reintentos LLM", "Errores", "Sin LLM"]],
        hide_index=True,
        use_container_width=True,
    )

with pestana_fallos:
    st.subheader("Verificaciones que no cumplieron")
    eventos = datos.get("eventos") or []
    fallos = _fallos_verificacion(eventos)
    if fallos.empty:
        st.success("Ninguna verificación falló en esta corrida.")
    else:
        st.dataframe(fallos, hide_index=True, use_container_width=True)
        st.caption(
            "Un fallo puede ser de decisión del agente o un falso negativo del patrón "
            "de evaluación (por ejemplo markdown que parte la frase esperada)."
        )

with pestana_eventos:
    st.subheader("Eventos crudos de la corrida")
    eventos = datos.get("eventos") or []
    if not eventos:
        st.info("No hay JSONL crudo para esta corrida en el equipo local.")
    else:
        filas = []
        for ev in eventos:
            etapas_ev = ev.get("etapas") or {}
            recursos_ev = ev.get("recursos") or {}
            filas.append(
                {
                    "Escenario": ev.get("escenario_id"),
                    "Rep.": ev.get("repeticion"),
                    "Tipo": ev.get("tipo"),
                    "Precisión": ev.get("precision"),
                    "Tracking": etapas_ev.get("tracking_s"),
                    "RAG": etapas_ev.get("rag_s"),
                    "Planner": etapas_ev.get("planner_s"),
                    "LLM": etapas_ev.get("llm_s"),
                    "Total": etapas_ev.get("total_s"),
                    "Δ RSS": recursos_ev.get("rss_mb_delta"),
                    "Reintentos": (ev.get("llm") or {}).get("reintentos"),
                    "Control sin LLM": ev.get("es_control_sin_llm"),
                    "Error": ev.get("error"),
                }
            )
        st.dataframe(pd.DataFrame(filas), hide_index=True, use_container_width=True)
