# EV3 — Observabilidad del agente LogiRuta

**Integrantes:** Eder Valdivia y Camilo Romero  
**Asignatura:** Ingeniería de Soluciones con IA (ISY1010)  
**Evaluación:** Parcial N°3, implementación de observabilidad (35% del ramo)

Este repositorio continúa el agente de la Mesa de Control de LogiRuta SpA. La línea base es el agente de la [EVA2](https://github.com/milotkg2/EV2-solucionesIA): consulta tracking en código, recupera procedimientos con RAG híbrido, mantiene memoria de sesión y propone acciones con aprobación humana simulada.

La EV3 mide ese agente. El encargo pide métricas de observabilidad, análisis de registros, un dashboard y recomendaciones fundamentadas en los datos observados.

## Estado

La línea base del agente está en este repositorio. Las métricas, los registros estructurados y el dashboard de la EV3 todavía no están implementados. El orden de trabajo está en [el plan](docs/plan_eva3.md) y el contraste con la pauta en [la rúbrica](docs/rubrica_eva3.md).

## Cómo ejecutar el agente de línea base

1. Crear un entorno virtual con Python 3.13 e instalar dependencias:

```bash
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Copiar `.env.example` como `.env` y completar `GROQ_API_KEY` en el equipo local. Ese archivo no se sube al repositorio.
3. Tener Ollama en ejecución con el modelo `nomic-embed-text` para los embeddings locales.
4. Construir el índice, si `data/vectorstore/` no existe:

```bash
py -3 -m src.ingest
```

5. Abrir la interfaz:

```bash
streamlit run src/app.py
```

6. Ejecutar la batería de escenarios ya definida:

```bash
py -3 -m src.evaluar
```

Las acciones siguen siendo simuladas: no se conecta ni modifica ningún sistema real de LogiRuta.

## Estructura

- `src/`: agente, tracking, recuperación, memoria, planner e interfaz Streamlit.
- `data/`: envíos simulados y fuentes operativas. El índice vectorial y la memoria SQLite se generan en local y no se versionan.
- `prompts/`: instrucciones de generación.
- `arquitectura/`: diagramas de la línea base.
- `docs/alcance.md`, `docs/tools.md`, `docs/reglas.md`: decisiones operativas heredadas.
- `docs/plan_eva3.md`: pasos de la EV3.
- `docs/rubrica_eva3.md`: indicadores IE1 a IE9 y qué evidencia cierra cada uno.

## Material de la evaluación

- Informe técnico de máximo cinco páginas, en Word o PDF, con capturas del dashboard y referencias APA.
- Este repositorio, con README suficiente para que otra persona ejecute el sistema.
- Presentación de 20 minutos: 10 de exposición y 10 de preguntas, con participación de ambos integrantes.
- Entrega por AVA y al correo del docente.
