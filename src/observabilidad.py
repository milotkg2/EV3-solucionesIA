"""Observabilidad del agente: esquema de evento, medicion de recursos y persistencia.

La EV3 mide el agente existente. Este modulo no cambia reglas operativas: registra
duraciones por etapa, recursos del proceso y, cuando viene de la bateria de escenarios,
el resultado de las verificaciones automaticas.

Los eventos crudos se escriben en data/observabilidad/crudo/ (fuera de git). El esquema
y los resumenes versionados se documentan en docs/esquema_evento.md.
"""

from __future__ import annotations

import json
import os
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import CONFIG_MODELOS, DIR_OBSERVABILIDAD

DIR_CRUDO = DIR_OBSERVABILIDAD / "crudo"
DIR_RESUMENES = DIR_OBSERVABILIDAD / "resumenes"

# La consulta se trunca para no persistir el prompt completo ni datos sensibles de sesion.
MAX_CONSULTA_RESUMEN = 160


def _ahora_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _rss_mb() -> float | None:
    """Memoria residente del proceso en MiB. Usa psutil si esta instalado."""
    try:
        import psutil

        return round(psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024), 2)
    except Exception:  # noqa: BLE001 - la metrica es opcional
        return None


def _cpu_percent() -> float | None:
    try:
        import psutil

        return float(psutil.Process(os.getpid()).cpu_percent(interval=None))
    except Exception:  # noqa: BLE001
        return None


def nueva_corrida_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]


def resumen_consulta(consulta: str) -> str:
    texto = " ".join((consulta or "").split())
    if len(texto) <= MAX_CONSULTA_RESUMEN:
        return texto
    return texto[: MAX_CONSULTA_RESUMEN - 1] + "…"


@dataclass
class ContextoObservabilidad:
    """Metadatos que el llamador aporta sin alterar la logica del agente."""

    corrida_id: str | None = None
    origen: str = "agente"  # agente | evaluar | streamlit
    escenario_id: str | None = None
    repeticion: int | None = None


@dataclass
class EtapasEvento:
    tracking_s: float = 0.0
    rag_s: float = 0.0
    planner_s: float = 0.0
    llm_s: float = 0.0
    total_s: float = 0.0


@dataclass
class RecursosEvento:
    rss_mb_inicio: float | None = None
    rss_mb_fin: float | None = None
    rss_mb_delta: float | None = None
    cpu_percent: float | None = None


@dataclass
class RagEvento:
    n_consultas: int = 0
    n_fragmentos: int = 0
    aspectos: list[str] = field(default_factory=list)


@dataclass
class LlmEvento:
    llamado: bool = False
    reintentos: int = 0
    tokens_entrada: int | None = None
    tokens_salida: int | None = None


@dataclass
class VerificacionesEvento:
    ok: int = 0
    total: int = 0
    detalle: list[dict[str, Any]] = field(default_factory=list)

    @property
    def precision(self) -> float | None:
        if self.total <= 0:
            return None
        return round(self.ok / self.total, 4)


@dataclass
class EventoObservabilidad:
    """Registro de una consulta. No incluye prompt, claves ni respuesta completa."""

    evento_id: str
    timestamp_utc: str
    origen: str
    tipo: str
    consulta_resumen: str
    proveedor_llm: str
    modelo: str
    etapas: EtapasEvento = field(default_factory=EtapasEvento)
    recursos: RecursosEvento = field(default_factory=RecursosEvento)
    rag: RagEvento = field(default_factory=RagEvento)
    llm: LlmEvento = field(default_factory=LlmEvento)
    corrida_id: str | None = None
    escenario_id: str | None = None
    repeticion: int | None = None
    codigo_envio: str | None = None
    error: str | None = None
    es_control_sin_llm: bool = False
    verificaciones: VerificacionesEvento | None = None

    def a_dict(self) -> dict[str, Any]:
        datos = asdict(self)
        if self.verificaciones is not None:
            datos["precision"] = self.verificaciones.precision
        else:
            datos["precision"] = None
        return datos


def modelo_activo() -> str:
    proveedor = CONFIG_MODELOS.proveedor_llm
    if proveedor == "groq":
        return CONFIG_MODELOS.modelo_groq
    if proveedor == "gemini":
        return CONFIG_MODELOS.modelo_gemini
    if proveedor == "ollama":
        return CONFIG_MODELOS.modelo_ollama
    return proveedor


def iniciar_medicion_recursos() -> RecursosEvento:
    # Primera lectura de CPU: psutil necesita una muestra previa para el porcentaje.
    _cpu_percent()
    return RecursosEvento(rss_mb_inicio=_rss_mb())


def cerrar_medicion_recursos(recursos: RecursosEvento) -> RecursosEvento:
    recursos.rss_mb_fin = _rss_mb()
    if recursos.rss_mb_inicio is not None and recursos.rss_mb_fin is not None:
        recursos.rss_mb_delta = round(recursos.rss_mb_fin - recursos.rss_mb_inicio, 2)
    recursos.cpu_percent = _cpu_percent()
    return recursos


def crear_evento(
    *,
    consulta: str,
    tipo: str,
    contexto: ContextoObservabilidad | None = None,
    codigo_envio: str | None = None,
    error: str | None = None,
    etapas: EtapasEvento | None = None,
    recursos: RecursosEvento | None = None,
    rag: RagEvento | None = None,
    llm: LlmEvento | None = None,
) -> EventoObservabilidad:
    ctx = contexto or ContextoObservabilidad()
    return EventoObservabilidad(
        evento_id=uuid.uuid4().hex,
        timestamp_utc=_ahora_iso(),
        origen=ctx.origen,
        tipo=tipo,
        consulta_resumen=resumen_consulta(consulta),
        proveedor_llm=CONFIG_MODELOS.proveedor_llm,
        modelo=modelo_activo(),
        etapas=etapas or EtapasEvento(),
        recursos=recursos or RecursosEvento(),
        rag=rag or RagEvento(),
        llm=llm or LlmEvento(),
        corrida_id=ctx.corrida_id,
        escenario_id=ctx.escenario_id,
        repeticion=ctx.repeticion,
        codigo_envio=codigo_envio,
        error=error,
        es_control_sin_llm=(tipo == "envio_no_encontrado"),
    )


def anexar_verificaciones(
    evento: EventoObservabilidad,
    checks: list[tuple[str, bool]],
) -> EventoObservabilidad:
    detalle = [{"verificacion": descripcion, "cumple": ok} for descripcion, ok in checks]
    evento.verificaciones = VerificacionesEvento(
        ok=sum(1 for _, ok in checks if ok),
        total=len(checks),
        detalle=detalle,
    )
    return evento


def persistir_evento(evento: EventoObservabilidad) -> Path:
    """Append del evento en JSONL. Un archivo por dia UTC y, si hay corrida, uno por corrida."""
    DIR_CRUDO.mkdir(parents=True, exist_ok=True)
    dia = datetime.now(timezone.utc).strftime("%Y%m%d")
    destino_dia = DIR_CRUDO / f"eventos_{dia}.jsonl"
    linea = json.dumps(evento.a_dict(), ensure_ascii=False)
    with destino_dia.open("a", encoding="utf-8") as archivo:
        archivo.write(linea + "\n")
    if evento.corrida_id:
        destino_corrida = DIR_CRUDO / f"corrida_{evento.corrida_id}.jsonl"
        with destino_corrida.open("a", encoding="utf-8") as archivo:
            archivo.write(linea + "\n")
    return destino_dia


def leer_eventos(ruta: Path) -> list[dict[str, Any]]:
    if not ruta.exists():
        return []
    eventos: list[dict[str, Any]] = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea:
            eventos.append(json.loads(linea))
    return eventos


def resumir_eventos(eventos: list[dict[str, Any]]) -> dict[str, Any]:
    """Agrega precision, errores y latencias para el dashboard y el informe."""
    if not eventos:
        return {
            "n_eventos": 0,
            "precision_global": None,
            "tasa_error": None,
            "latencia_media_total_s": None,
            "por_escenario": {},
        }

    def _es_error(ev: dict[str, Any]) -> bool:
        if ev.get("tipo") == "error" or ev.get("error"):
            return True
        return False

    con_precision = [ev for ev in eventos if ev.get("precision") is not None]
    precision_global = (
        round(sum(ev["precision"] for ev in con_precision) / len(con_precision), 4)
        if con_precision
        else None
    )
    # envio_no_encontrado es control esperado, no falla operativa.
    medibles_error = [ev for ev in eventos if not ev.get("es_control_sin_llm")]
    tasa_error = (
        round(sum(1 for ev in medibles_error if _es_error(ev)) / len(medibles_error), 4)
        if medibles_error
        else None
    )
    totales = [ev.get("etapas", {}).get("total_s", 0.0) or 0.0 for ev in eventos]
    latencia_media = round(sum(totales) / len(totales), 3) if totales else None

    por_escenario: dict[str, Any] = {}
    for ev in eventos:
        clave = ev.get("escenario_id") or "(sin_escenario)"
        bucket = por_escenario.setdefault(
            clave,
            {
                "n": 0,
                "precisiones": [],
                "latencias_total_s": [],
                "errores": 0,
                "controles_sin_llm": 0,
            },
        )
        bucket["n"] += 1
        if ev.get("precision") is not None:
            bucket["precisiones"].append(ev["precision"])
        bucket["latencias_total_s"].append(ev.get("etapas", {}).get("total_s", 0.0) or 0.0)
        if ev.get("es_control_sin_llm"):
            bucket["controles_sin_llm"] += 1
        elif _es_error(ev):
            bucket["errores"] += 1

    resumen_escenarios: dict[str, Any] = {}
    for clave, bucket in por_escenario.items():
        precis = bucket["precisiones"]
        lats = bucket["latencias_total_s"]
        resumen_escenarios[clave] = {
            "n": bucket["n"],
            "precision_media": round(sum(precis) / len(precis), 4) if precis else None,
            "latencia_media_total_s": round(sum(lats) / len(lats), 3) if lats else None,
            "errores": bucket["errores"],
            "controles_sin_llm": bucket["controles_sin_llm"],
        }

    return {
        "n_eventos": len(eventos),
        "precision_global": precision_global,
        "tasa_error": tasa_error,
        "latencia_media_total_s": latencia_media,
        "por_escenario": resumen_escenarios,
    }


def guardar_resumen_corrida(corrida_id: str, eventos: list[dict[str, Any]]) -> Path:
    DIR_RESUMENES.mkdir(parents=True, exist_ok=True)
    resumen = {
        "corrida_id": corrida_id,
        "generado_utc": _ahora_iso(),
        "proveedor_llm": CONFIG_MODELOS.proveedor_llm,
        "modelo": modelo_activo(),
        **resumir_eventos(eventos),
    }
    destino = DIR_RESUMENES / f"resumen_{corrida_id}.json"
    destino.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    return destino
