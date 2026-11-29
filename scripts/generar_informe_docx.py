"""Genera el Word del informe EV3 con figuras embebidas.

Las secciones 7 y 8 quedan como marcadores para redacción del equipo (sin IA).
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

RAIZ = Path(__file__).resolve().parent.parent
CAPTURAS = RAIZ / "evidencias" / "capturas"
SALIDA = RAIZ / "evidencias" / "Informe_EV3_Observabilidad_LogiRuta.docx"


def _set_run_font(run, size: float = 10, bold: bool = False) -> None:
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    run.font.size = Pt(size)
    run.bold = bold


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        _set_run_font(run, size=12 if level == 1 else 11, bold=True)


def add_para(doc: Document, text: str, *, bold: bool = False, italic: bool = False) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.space_before = Pt(0)
    run = p.add_run(text)
    _set_run_font(run, size=10, bold=bold)
    run.italic = italic


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    _set_run_font(run, size=10)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        _set_run_font(run, size=9, bold=True)
    for r_i, row in enumerate(rows):
        for c_i, value in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            run = cell.paragraphs[0].add_run(value)
            _set_run_font(run, size=9)
    doc.add_paragraph()


def add_figure(doc: Document, path: Path, caption: str, width_cm: float = 15.5) -> None:
    if not path.exists():
        add_para(doc, f"[Falta imagen: {path.name}]", italic=True)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(caption)
    _set_run_font(r, size=9, bold=False)
    r.italic = True


def add_placeholder_box(doc: Document, titulo: str, ayuda: str) -> None:
    add_heading(doc, titulo, level=1)
    add_para(doc, "[ESCRIBIR SIN IA]", bold=True)
    add_para(doc, ayuda, italic=True)
    for _ in range(4):
        add_para(doc, "_" * 78)


def main() -> None:
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run(
        "Informe técnico EV3 — Observabilidad del agente LogiRuta"
    )
    _set_run_font(r, size=14, bold=True)

    for linea in [
        "Asignatura: Ingeniería de Soluciones con IA (ISY1010)",
        "Evaluación: Parcial N°3 — implementación de observabilidad",
        "Integrantes: Eder Valdivia y Camilo Romero",
        "Repositorio: https://github.com/milotkg2/EV3-solucionesIA",
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(linea)
        _set_run_font(run, size=10)

    add_para(
        doc,
        "Nota: las secciones 7 y 8 deben completarlas los integrantes sin apoyo de IA. "
        "Máximo orientativo: 5 páginas al exportar a PDF.",
        italic=True,
    )

    # 1
    add_heading(doc, "1. Introducción y objetivo")
    add_para(
        doc,
        "El agente de la Mesa de Control de LogiRuta (línea base EVA2) consulta tracking "
        "en código, recupera procedimientos con RAG híbrido, planifica acciones con "
        "aprobación humana simulada y genera respuestas con un LLM. La EV3 no reescribe "
        "ese flujo: lo mide.",
    )
    add_para(
        doc,
        "Objetivo. Instrumentar el agente, ejecutar escenarios con datos distintos, "
        "calcular precisión, consistencia, frecuencia de errores, latencia y uso de "
        "recursos, visualizarlos en un dashboard y proponer mejoras ancladas a esos datos.",
    )
    add_para(
        doc,
        "Alcance. Observabilidad local (JSONL + resúmenes), batería ESC-01 a ESC-07 y "
        "dashboard Streamlit. Fuera de alcance: conectar sistemas reales de LogiRuta o "
        "cambiar el stack de embeddings/RAG solo por esta evaluación.",
    )

    # 2
    add_heading(doc, "2. Metodología")
    add_heading(doc, "2.1 Instrumentación", level=2)
    add_para(
        doc,
        "Cada consulta produce un evento (docs/esquema_evento.md) con etapas "
        "(tracking, rag, planner, llm, total), recursos del proceso (RSS/CPU vía psutil), "
        "metadatos de RAG/LLM y, en la batería, el detalle de verificaciones. Los crudos "
        "quedan en data/observabilidad/crudo/ (fuera de git); los resúmenes en "
        "data/observabilidad/resumenes/.",
    )
    add_heading(doc, "2.2 Escenarios y corrida de referencia", level=2)
    add_para(
        doc,
        "Se reutilizó src/evaluar.py (ESC-01…ESC-07): congestión, cliente ausente, "
        "dirección incompleta, quiebre de hub, temporada alta, consulta de políticas y "
        "código inexistente (control sin LLM).",
    )
    add_table(
        doc,
        ["Parámetro", "Valor"],
        [
            ["Corrida", "20261128T043226Z-783c810c"],
            ["Repeticiones", "3 por escenario (21 eventos)"],
            ["Proveedor / modelo", "Groq · openai/gpt-oss-120b"],
            ["Embeddings", "Ollama local · nomic-embed-text"],
            ["Temperatura", "0.1"],
        ],
    )
    add_para(
        doc,
        "Definiciones. Precisión = verificaciones OK / total. Consistencia = fracción "
        "de repeticiones con precisión 1.0. Error = tipo error o mensaje de fallo "
        "(ESC-07 no cuenta como error). Latencia = tiempos por etapa. Recursos = Δ RSS "
        "y CPU del proceso.",
    )
    add_heading(doc, "2.3 Dashboard", level=2)
    add_para(
        doc,
        "Página Streamlit src/pages/1_Observabilidad.py (streamlit run src/app.py), "
        "con filtro por corrida y las cinco métricas por escenario.",
    )
    add_figure(
        doc,
        CAPTURAS / "fig01_kpis_filtro.png",
        "Figura 1. KPIs globales de la corrida de consistencia.",
        width_cm=15.0,
    )
    add_figure(
        doc,
        CAPTURAS / "fig02_latencia_etapas.png",
        "Figura 2. Latencia media por etapa y escenario.",
        width_cm=15.0,
    )

    # 3
    add_heading(doc, "3. Resultados")
    add_heading(doc, "3.1 Métricas globales", level=2)
    add_table(
        doc,
        ["Métrica", "Valor"],
        [
            ["Precisión global", "0.9905 (99.1 %)"],
            ["Consistencia global", "0.9524 (95.2 %)"],
            ["Tasa de error", "0.0"],
            ["Latencia media total", "8.87 s"],
            ["Δ RSS medio", "3.53 MiB"],
            ["Reintentos LLM", "0"],
        ],
    )
    add_heading(doc, "3.2 Por escenario (medias de 3 repeticiones)", level=2)
    add_table(
        doc,
        ["Esc.", "Prec.", "Cons.", "Total (s)", "LLM (s)", "RAG (s)", "Notas"],
        [
            ["ESC-01", "1.00", "1.00", "8.37", "5.17", "3.18", ""],
            ["ESC-02", "0.93", "0.67", "7.42", "5.01", "2.40", "1 fallo de check"],
            ["ESC-03", "1.00", "1.00", "17.09", "14.62", "2.45", "Peor latencia"],
            ["ESC-04", "1.00", "1.00", "11.87", "9.36", "2.50", ""],
            ["ESC-05", "1.00", "1.00", "11.52", "9.05", "2.46", ""],
            ["ESC-06", "1.00", "1.00", "5.85", "3.74", "2.11", "Políticas"],
            ["ESC-07", "1.00", "1.00", "0.003", "0.00", "0.00", "Sin LLM"],
        ],
    )
    add_figure(
        doc,
        CAPTURAS / "fig03_precision_consistencia.png",
        "Figura 3. Precisión y consistencia por escenario.",
        width_cm=14.5,
    )
    add_para(
        doc,
        "Desglose de latencia (media global): LLM ≈ 76 % (6.71 s); RAG ≈ 24 % (2.16 s); "
        "tracking y planner ≈ 0. Rango LLM en diagnósticos: 3.7–18.4 s.",
    )

    # 4
    add_heading(doc, "4. Análisis de logs y cuellos de botella")
    add_bullet(
        doc,
        "Generación = cuello principal. ESC-03 concentra el peor caso (LLM 14.6 s). "
        "La temperatura 0.1 no estabiliza el tiempo de respuesta del proveedor.",
    )
    add_bullet(
        doc,
        "RAG = segundo costo fijo. Los diagnósticos disparan 6–7 consultas por aspecto "
        "(~2.6 s). ESC-06 (una consulta) aún paga ~2.1 s de recuperación local.",
    )
    add_bullet(
        doc,
        "Control sin alucinación. ESC-07 responde en ~3 ms sin llamar al modelo.",
    )
    add_bullet(
        doc,
        "Inconsistencia ESC-02: en r2 el modelo afirmó “No corresponde compensación”, "
        "pero el markdown partió el patrón regex → falso negativo de medición "
        "(precisión 0.93; consistencia 0.67).",
    )
    add_bullet(
        doc,
        "Sin errores ni reintentos de cuota en esta corrida (tasa_error = 0, "
        "reintentos_llm = 0), con pausa de 15 s entre casos.",
    )
    add_figure(
        doc,
        CAPTURAS / "fig04_fallos_verificacion.png",
        "Figura 4. Fallos de verificación en la corrida de consistencia.",
        width_cm=14.5,
    )

    # 5
    add_heading(doc, "5. Recomendaciones")
    add_table(
        doc,
        ["#", "Recomendación", "Métrica que la sostiene"],
        [
            [
                "R1",
                "Cachear o fusionar consultas RAG por aspecto",
                "RAG 2.16 s; 6–7 búsquedas/diagnóstico",
            ],
            [
                "R2",
                "Acotar salida / varianza del LLM; registrar tokens",
                "LLM 6.71 s media; pico 18.4 s",
            ],
            [
                "R3",
                "Ampliar caminos “sin LLM” cuando el planner ya decide",
                "ESC-07 ~0 s vs ~9 s con generación",
            ],
            [
                "R4",
                "Normalizar texto antes de los checks de consistencia",
                "ESC-02 consistencia 0.67 por falso negativo",
            ],
            [
                "R5",
                "Cola, límites de concurrencia y alertas p95",
                "Pausa por cuota; demo local no escala sola",
            ],
        ],
    )

    # 6
    add_heading(doc, "6. Seguridad y uso responsable")
    add_bullet(
        doc,
        "Hacia el proveedor cloud: prompt de sistema + consulta + hechos ya calculados "
        "+ fragmentos [F#] (+ plan si aplica). No se envían CSV, índice, SQLite ni .env.",
    )
    add_bullet(
        doc,
        "Embeddings en local (Ollama): la recuperación no sube el corpus a la nube.",
    )
    add_bullet(
        doc,
        "Observabilidad: consulta truncada (160 caracteres); sin prompt completo ni "
        "respuesta del modelo en el JSONL versionable.",
    )
    add_bullet(doc, "Claves solo en .env local.")
    add_bullet(
        doc,
        "Aprobación humana: el planner puede exigir aprobación; la UI simula "
        "aprobar/cerrar sin ejecutar pagos ni cambios en sistemas reales.",
    )
    add_bullet(
        doc,
        "Normativa de consumidor: el RAG recupera fuentes externas; el agente debe "
        "citarlas y no inventar plazos (ESC-05 / ESC-07).",
    )

    # 7 y 8 — placeholders
    add_placeholder_box(
        doc,
        "7. Conclusiones",
        "Resumen propio de ambos integrantes: qué aportó la observabilidad, qué "
        "cambiarían primero y qué límites aceptan para un uso productivo. No copiar el §4.",
    )
    add_placeholder_box(
        doc,
        "8. Reflexión personal",
        "Eder Valdivia — ½ a ¾ página: aprendizajes, rol, dificultades y criterio ético. "
        "Luego Camilo Romero — ½ a ¾ página con el mismo esquema.",
    )

    # 9
    add_heading(doc, "9. Declaración de uso de IA")
    add_para(
        doc,
        "Se utilizó Cursor (asistente de código) para: instrumentación de observabilidad, "
        "dashboard Streamlit, ejecución guiada de la batería, borradores de "
        "recomendaciones/seguridad e informe, y generación de figuras a partir de los "
        "registros. No se usó IA para las conclusiones finales ni para la reflexión "
        "personal de cada integrante (secciones 7 y 8). Todo texto asistido fue revisado "
        "y contrastado con la corrida 20261128T043226Z-783c810c y el código del "
        "repositorio. Guía institucional: https://bibliotecas.duoc.cl/ia",
    )

    # Referencias
    add_heading(doc, "Referencias")
    refs = [
        "American Psychological Association. (2020). Publication manual of the American "
        "Psychological Association (7.ª ed.).",
        "Duoc UC. (n.d.). Guía de uso de inteligencia artificial. Bibliotecas Duoc UC. "
        "https://bibliotecas.duoc.cl/ia",
        "LangChain. (n.d.). LangChain documentation. https://python.langchain.com/",
        "Ollama. (n.d.). nomic-embed-text model card. "
        "https://ollama.com/library/nomic-embed-text",
        "Streamlit Inc. (n.d.). Streamlit documentation. https://docs.streamlit.io/",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(ref)
        _set_run_font(run, size=9)

    # Anexos (evidencia complementaria; no reemplazan el cuerpo ≤5 páginas)
    doc.add_page_break()
    add_heading(doc, "Anexo A. Evidencia de observabilidad y capturas")
    add_para(
        doc,
        "Este anexo documenta capturas del dashboard Streamlit y la ubicación de la "
        "evidencia reproducible en el repositorio. Las Figuras 1–4 del cuerpo se generaron "
        "desde el resumen de la corrida; aquí se muestran pantallas reales de la UI.",
        italic=True,
    )
    add_para(
        doc,
        "Corrida de referencia: 20261128T043226Z-783c810c · Groq · openai/gpt-oss-120b · "
        "21 eventos (7 escenarios × 3 repeticiones).",
    )

    add_heading(doc, "A.1 Capturas de la interfaz Streamlit", level=2)
    add_para(
        doc,
        "Obtenidas con streamlit run src/app.py → página Observabilidad, filtro en la "
        "corrida de consistencia.",
    )
    ui_figs = [
        (
            CAPTURAS / "ui_fig01_kpis.png",
            "Anexo A.1. Dashboard — KPIs y metadatos de la corrida (UI Streamlit).",
        ),
        (
            CAPTURAS / "ui_fig02_latencia.png",
            "Anexo A.2. Pestaña Latencia por etapa (UI Streamlit).",
        ),
        (
            CAPTURAS / "ui_fig02_overview.png",
            "Anexo A.3. Vista general de latencia / KPIs (UI Streamlit).",
        ),
        (
            CAPTURAS / "ui_fig03_escenarios.png",
            "Anexo A.4. Pestaña Por escenario — tabla de métricas (UI Streamlit).",
        ),
        (
            CAPTURAS / "ui_fig04_fallos.png",
            "Anexo A.5. Pestaña Fallos de verificación — ESC-02 r2 (UI Streamlit).",
        ),
    ]
    for path, caption in ui_figs:
        add_figure(doc, path, caption, width_cm=14.0)

    add_heading(doc, "A.2 Figuras del cuerpo (archivo fuente)", level=2)
    add_para(
        doc,
        "Las mismas figuras del informe están en evidencias/capturas/ para regeneración:",
    )
    add_table(
        doc,
        ["Archivo", "Contenido"],
        [
            ["fig01_kpis_filtro.png", "KPIs globales"],
            ["fig02_latencia_etapas.png", "Latencia por etapa"],
            ["fig03_precision_consistencia.png", "Precisión y consistencia"],
            ["fig04_fallos_verificacion.png", "Fallos de verificación"],
        ],
    )
    add_para(
        doc,
        "Regenerar figuras: py -3 scripts/generar_capturas_informe.py",
        italic=True,
    )

    add_heading(doc, "A.3 Evidencia de escenarios y registros", level=2)
    add_para(
        doc,
        "Además de las capturas, la batería deja evidencia textual y JSON en el "
        "repositorio (y eventos crudos locales fuera de git):",
    )
    add_table(
        doc,
        ["Ubicación", "Qué contiene"],
        [
            [
                "evidencias/escenarios/ESC-01.md … ESC-07.md",
                "Consulta, hechos, fragmentos, respuesta y checks por escenario",
            ],
            [
                "evidencias/escenarios/RESUMEN.md",
                "Tabla resumen de la última batería",
            ],
            [
                "evidencias/escenarios/resultados.json",
                "Resultados estructurados de las corridas",
            ],
            [
                "data/observabilidad/resumenes/resumen_20261128T043226Z-783c810c.json",
                "Agregado de precisión, consistencia, latencias y recursos",
            ],
            [
                "data/observabilidad/crudo/corrida_….jsonl",
                "Eventos crudos locales (no versionados)",
            ],
            [
                "docs/esquema_evento.md",
                "Esquema de campos del evento",
            ],
            [
                "docs/recomendaciones_eva3.md",
                "Recomendaciones ampliadas con métricas",
            ],
            [
                "docs/seguridad_uso_responsable.md",
                "Diseño de seguridad y uso responsable",
            ],
        ],
    )
    add_para(
        doc,
        "Reproducir la evidencia: py -3 -m src.ingest → "
        "py -3 -m src.evaluar --repeticiones 3 → streamlit run src/app.py.",
        italic=True,
    )

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    doc.save(SALIDA)
    print(f"OK: {SALIDA}")


if __name__ == "__main__":
    main()
