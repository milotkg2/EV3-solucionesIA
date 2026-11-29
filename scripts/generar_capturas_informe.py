"""Genera las cuatro figuras del informe a partir del resumen de corrida."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from src.observabilidad import cargar_eventos_corrida

RAIZ = Path(__file__).resolve().parent.parent
OUT = RAIZ / "evidencias" / "capturas"
CORRIDA = "20261128T043226Z-783c810c"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    resumen = json.loads(
        (RAIZ / "data/observabilidad/resumenes" / f"resumen_{CORRIDA}.json").read_text(
            encoding="utf-8"
        )
    )
    esc = resumen["por_escenario"]
    ids = sorted(esc)

    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.titlesize": 12,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        }
    )

    # Figura 1 — KPIs
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.axis("off")
    kpis = [
        ("Precisión", f"{resumen['precision_global'] * 100:.1f}%"),
        ("Consistencia", f"{resumen['consistencia_global'] * 100:.1f}%"),
        ("Tasa de error", f"{resumen['tasa_error'] * 100:.1f}%"),
        ("Latencia media", f"{resumen['latencia_media_total_s']:.2f} s"),
        ("Δ RSS medio", f"{resumen['recursos_medios']['rss_mb_delta']:.2f} MiB"),
    ]
    ax.set_title(
        f"Figura 1 · KPIs globales · corrida {resumen['corrida_id']}\n"
        f"{resumen['proveedor_llm']} · {resumen['modelo']} · {resumen['n_eventos']} eventos",
        pad=12,
    )
    for i, (nombre, valor) in enumerate(kpis):
        x = 0.02 + i * 0.2
        ax.text(x, 0.62, nombre, transform=ax.transAxes, fontsize=9, color="#444444")
        ax.text(x, 0.28, valor, transform=ax.transAxes, fontsize=16, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "fig01_kpis_filtro.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Figura 2 — latencia por etapa
    etapas = ["tracking_s", "rag_s", "planner_s", "llm_s"]
    labels = ["Tracking", "RAG", "Planner", "LLM"]
    x = np.arange(len(ids))
    width = 0.2
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for i, (etapa, label) in enumerate(zip(etapas, labels)):
        vals = [esc[e]["latencia_media_etapas_s"][etapa] for e in ids]
        ax.bar(x + (i - 1.5) * width, vals, width, label=label)
    ax.set_xticks(x)
    ax.set_xticklabels(ids)
    ax.set_ylabel("Segundos (media)")
    ax.set_title("Figura 2 · Latencia media por etapa y escenario")
    ax.legend(ncols=4, fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "fig02_latencia_etapas.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Figura 3 — precisión y consistencia
    fig, ax = plt.subplots(figsize=(10, 4.2))
    prec = [esc[e]["precision_media"] for e in ids]
    cons = [esc[e]["consistencia"] for e in ids]
    w = 0.35
    ax.bar(x - w / 2, prec, w, label="Precisión")
    ax.bar(x + w / 2, cons, w, label="Consistencia")
    ax.set_ylim(0, 1.15)
    ax.set_xticks(x)
    ax.set_xticklabels(ids)
    ax.set_ylabel("Proporción")
    ax.set_title("Figura 3 · Precisión y consistencia por escenario (3 repeticiones)")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    for i, _ in enumerate(ids):
        if cons[i] < 1:
            ax.annotate(
                f"{cons[i]:.2f}",
                (i + w / 2, cons[i] + 0.03),
                ha="center",
                fontsize=8,
                color="#b00020",
            )
    fig.tight_layout()
    fig.savefig(OUT / "fig03_precision_consistencia.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Figura 4 — fallos
    eventos = cargar_eventos_corrida(CORRIDA)
    fallos = []
    for ev in eventos:
        for item in (ev.get("verificaciones") or {}).get("detalle") or []:
            if not item.get("cumple"):
                fallos.append(
                    {
                        "esc": ev.get("escenario_id"),
                        "rep": ev.get("repeticion"),
                        "check": item.get("verificacion"),
                        "prec": ev.get("precision"),
                    }
                )
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.axis("off")
    ax.set_title(
        "Figura 4 · Fallos de verificación en la corrida de consistencia",
        pad=14,
    )
    if not fallos:
        ax.text(
            0.5,
            0.5,
            "Ninguna verificación falló.",
            ha="center",
            va="center",
            transform=ax.transAxes,
        )
    else:
        lineas = [
            "Escenario   Rep.   Precisión   Verificación fallida",
            "-" * 88,
        ]
        for f in fallos:
            lineas.append(
                f"{f['esc']:<10}  r{f['rep']:<4}  {f['prec']:<10}  {f['check']}"
            )
        lineas += [
            "",
            "Nota: en ESC-02 r2 el modelo sí indicó “No corresponde compensación”;",
            "el patrón regex falló por markdown (**…**). Falso negativo de evaluación.",
        ]
        ax.text(
            0.02,
            0.95,
            "\n".join(lineas),
            transform=ax.transAxes,
            va="top",
            family="monospace",
            fontsize=9,
        )
    fig.tight_layout()
    fig.savefig(OUT / "fig04_fallos_verificacion.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    print("OK:", sorted(p.name for p in OUT.glob("fig0*.png")))


if __name__ == "__main__":
    main()
