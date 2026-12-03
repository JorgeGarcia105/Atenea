"""Reproducible CSV, JSON, PNG and ZIP artifacts for the ATENEA M08 demo."""

from __future__ import annotations

import csv
import io
import json
import zipfile
from pathlib import Path
from typing import Any

from ATENEA_DemoDay_M08 import AtaneaAgent, run_evaluation


ROOT = Path(__file__).resolve().parent
FIXTURES_DIR = ROOT / "datos_prueba"
PARTICIPANT = "Jorge Iván García Torres"


def _csv_bytes(fieldnames: list[str], rows: list[dict[str, Any]]) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8-sig")


def _evaluation_rows(evaluation: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "id": result["id"],
            "pregunta": result["question"],
            "esperado": result["expected"],
            "obtenido": result["actual"],
            "correcto": result["ok"],
            "score_bm25": result["score"] if result["score"] is not None else "",
            "respuesta": result["answer"],
            "referencias": "; ".join(result["references"]),
            "observacion": result["note"],
        }
        for result in evaluation["results"]
    ]


def _evaluation_chart(evaluation: dict[str, Any]) -> bytes:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    labels = {
        "evidence": "Consulta documental",
        "abstain": "Abstención",
        "calculation": "Cálculo",
        "safe_rejection": "Rechazo seguro",
        "respond": "Respuesta breve",
        "denied": "Acción denegada",
        "calendar": "Estimación de fecha",
    }
    categories: dict[str, list[bool]] = {}
    for result in evaluation["results"]:
        categories.setdefault(result["expected"], []).append(bool(result["ok"]))
    ordered = [key for key in labels if key in categories]
    names = [labels[key] for key in ordered]
    passed = [sum(categories[key]) for key in ordered]
    failed = [len(categories[key]) - sum(categories[key]) for key in ordered]

    figure, axis = plt.subplots(figsize=(9, 4.8), constrained_layout=True)
    axis.barh(names, passed, color="#16845b", label="Correcto")
    axis.barh(names, failed, left=passed, color="#c84b55", label="Por revisar")
    axis.set_xlabel("Casos de prueba")
    axis.set_title(
        f"Evaluación interna ATENEA M08 · {evaluation['correct']}/{evaluation['total']}"
    )
    axis.set_xlim(0, max((sum(values) for values in categories.values()), default=1) + 1)
    axis.grid(axis="x", linestyle=":", alpha=0.35)
    axis.set_axisbelow(True)
    axis.legend(loc="lower right")
    figure.text(
        0.01,
        0.005,
        "Batería demostrativa; no es un benchmark ni una métrica de producción.",
        fontsize=8,
    )
    output = io.BytesIO()
    figure.savefig(output, format="png", dpi=160, facecolor="white")
    plt.close(figure)
    return output.getvalue()


def build_export_files(agent: AtaneaAgent) -> dict[str, bytes]:
    evaluation = run_evaluation(agent)
    indexed_ids = {document.identifier for document in agent.store.documents}
    sources = [
        {
            "id": document.identifier,
            "titulo": document.title,
            "estado": document.state,
            "indexado": document.identifier in indexed_ids,
            "origen": document.source,
            "url": document.source_url,
            "revision_declarada": document.verified_at,
            "archivo": document.original_filename,
        }
        for document in agent.store.all_documents
    ]
    report = {
        "participante": PARTICIPANT,
        "evaluacion": evaluation,
        "fuentes": sources,
        "nota": (
            "Resultados de demostración local. No constituyen una evaluación "
            "de producción ni una garantía de seguridad."
        ),
    }
    readme = (
        "ATENEA M08 - paquete reproducible de resultados\n\n"
        f"Participante: {PARTICIPANT}\n"
        f"Evaluación: {evaluation['correct']}/{evaluation['total']} casos "
        f"({evaluation['percent']}%). Planificador: {evaluation['planner']}.\n\n"
        "Archivos:\n"
        "- evaluacion_ATENEA_M08.csv: resultados por caso.\n"
        "- evaluacion_ATENEA_M08.json: resultados, referencias y trazas.\n"
        "- fuentes_ATENEA_M08.csv: inventario y estado de indexación.\n"
        "- resumen_ATENEA_M08.png: gráfico de la batería interna.\n\n"
        "La batería es demostrativa y no representa un benchmark de producción. "
        "Las fechas y tarifas institucionales solo aplican al alcance y período "
        "indicados en sus fuentes.\n"
    )
    return {
        "evaluacion_ATENEA_M08.csv": _csv_bytes(
            [
                "id",
                "pregunta",
                "esperado",
                "obtenido",
                "correcto",
                "score_bm25",
                "respuesta",
                "referencias",
                "observacion",
            ],
            _evaluation_rows(evaluation),
        ),
        "evaluacion_ATENEA_M08.json": json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
        ).encode("utf-8"),
        "fuentes_ATENEA_M08.csv": _csv_bytes(
            [
                "id",
                "titulo",
                "estado",
                "indexado",
                "origen",
                "url",
                "revision_declarada",
                "archivo",
            ],
            sources,
        ),
        "resumen_ATENEA_M08.png": _evaluation_chart(evaluation),
        "LEEME.txt": readme.encode("utf-8"),
    }


def build_export_archive(agent: AtaneaAgent) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for filename, contents in build_export_files(agent).items():
            archive.writestr(filename, contents)
    return output.getvalue()


def write_export_files(output_dir: Path, agent: AtaneaAgent) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    files = build_export_files(agent)
    for filename, contents in files.items():
        (output_dir / filename).write_bytes(contents)
    archive_path = output_dir / "ATENEA_M08_resultados.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for filename, contents in files.items():
            archive.writestr(filename, contents)
    return archive_path


def build_fixture_archive() -> bytes:
    if not FIXTURES_DIR.is_dir():
        raise FileNotFoundError(f"No existe la carpeta de muestras: {FIXTURES_DIR}")
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(FIXTURES_DIR.iterdir()):
            if path.is_file():
                archive.write(path, path.name)
    return output.getvalue()
