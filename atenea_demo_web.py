"""Local web demonstration for the ATENEA LangGraph agent."""

from __future__ import annotations

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from ATENEA_DemoDay_M08 import (
    ALLOWED_STATES,
    AtaneaAgent,
    MAX_UPLOAD_BYTES,
    QwenPlanner,
    RulePlanner,
    relevant_excerpt,
    run_evaluation,
    save_uploaded_document,
)
from atenea_exports import build_export_archive, build_fixture_archive


ROOT = Path(__file__).resolve().parent
MAX_REQUEST_BYTES = 8_192
MAX_UPLOAD_REQUEST_BYTES = MAX_UPLOAD_BYTES * 8 + 16_384


def document_payload(document: Any, indexed: bool, question: str = "") -> dict[str, Any]:
    return {
        "id": document.identifier,
        "title": document.title,
        "state": document.state,
        "source": document.source,
        "source_url": document.source_url,
        "verified_at": document.verified_at,
        "original_filename": document.original_filename,
        "indexed": indexed,
        "excerpt": relevant_excerpt(document.content, question) if indexed else "",
    }


def response_payload(
    response: Any,
    agent: AtaneaAgent,
    question: str = "",
) -> dict[str, Any]:
    documents = {
        document.identifier: document
        for document in agent.store.all_documents
    }
    indexed_ids = {document.identifier for document in agent.store.documents}
    return {
        "answer": response.answer,
        "action": response.action,
        "references": list(response.references),
        "sources": [
            document_payload(
                documents[identifier],
                identifier in indexed_ids,
                question,
            )
            for identifier in response.references
            if identifier in documents
        ],
        "audit": list(response.audit),
        "pending_approval": response.pending_approval,
        "thread_id": response.thread_id,
    }


def create_handler(
    agent: AtaneaAgent,
    planner_label: str,
    qwen_agent: AtaneaAgent | None = None,
) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def _agent_for(self, planner_name: object) -> AtaneaAgent:
            if planner_name == "rules":
                return agent
            if planner_name == "qwen" and qwen_agent is not None:
                return qwen_agent
            raise ValueError(
                "Planificador no disponible. Inicia el servidor con --use-model "
                "para habilitar Qwen local."
            )

        @staticmethod
        def _question(payload: dict[str, Any]) -> str:
            question = payload.get("question")
            if not isinstance(question, str) or not question.strip():
                raise ValueError("Escribe una solicitud antes de continuar.")
            return question.strip()

        def _same_origin(self) -> bool:
            """Rechaza POST desde otros sitios web (CSRF) y DNS rebinding.

            - Host debe ser el del propio servidor local.
            - Origin, si existe, debe ser el propio servidor local.
            - Content-Type debe ser application/json, lo que obliga a los
              navegadores a hacer una comprobación previa (preflight) que
              este servidor no autoriza para otros orígenes.
            """
            port = self.server.server_address[1]
            hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
            origin = self.headers.get("Origin")
            content_type = self.headers.get("Content-Type", "").split(";")[0].strip()
            return (
                self.headers.get("Host") in hosts
                and (origin is None or origin in {f"http://{host}" for host in hosts})
                and content_type.casefold() == "application/json"
            )

        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(encoded)

        def _send_download(
            self,
            contents: bytes,
            filename: str,
            content_type: str,
        ) -> None:
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(contents)))
            self.send_header(
                "Content-Disposition",
                f'attachment; filename="{filename}"',
            )
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(contents)

        def _read_json(self, max_bytes: int = MAX_REQUEST_BYTES) -> dict[str, Any]:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0 or content_length > max_bytes:
                raise ValueError("El cuerpo de la solicitud está vacío o excede el límite.")
            value = json.loads(self.rfile.read(content_length))
            if not isinstance(value, dict):
                raise ValueError("El cuerpo debe ser un objeto JSON.")
            return value

        def _read_page(self, filename: str) -> bytes | None:
            try:
                return (ROOT / filename).read_bytes()
            except OSError:
                self._send_json(
                    500,
                    {"error": f"No se encontró el archivo {filename} junto al servidor."},
                )
                return None

        def do_GET(self) -> None:
            if self.path == "/api/exports.zip":
                try:
                    contents = build_export_archive(agent)
                except (ImportError, OSError, RuntimeError, ValueError) as exc:
                    self._send_json(
                        500,
                        {"error": f"No se pudieron generar los resultados: {exc}"},
                    )
                    return
                self._send_download(
                    contents,
                    "ATENEA_M08_resultados.zip",
                    "application/zip",
                )
                return
            if self.path == "/api/fixtures.zip":
                try:
                    contents = build_fixture_archive()
                except (FileNotFoundError, OSError, RuntimeError, ValueError) as exc:
                    self._send_json(
                        500,
                        {"error": f"No se pudo preparar el paquete de prueba: {exc}"},
                    )
                    return
                self._send_download(
                    contents,
                    "ATENEA_M08_Datos_Prueba.zip",
                    "application/zip",
                )
                return
            if self.path == "/api/documents":
                all_documents = agent.store.all_documents
                indexed_ids = {document.identifier for document in agent.store.documents}
                self._send_json(
                    200,
                    {
                        "documents": [
                            document_payload(
                                document,
                                document.identifier in indexed_ids,
                            )
                            for document in all_documents
                        ],
                        "upload_limit_bytes": MAX_UPLOAD_BYTES,
                        "accepted_extensions": [".txt", ".md"],
                    },
                )
                return
            if self.path == "/atena_demo_universidad.html":
                page = self._read_page("atena_demo_universidad.html")
                if page is None:
                    return
            elif self.path in {"/", "/index.html"}:
                raw_page = self._read_page("atenea_demo.html")
                if raw_page is None:
                    return
                page = raw_page.replace(
                    b"__PLANNER_MODE__",
                    planner_label.encode("utf-8"),
                ).replace(
                    b"__QWEN_DISABLED__",
                    b"disabled" if qwen_agent is None else b"",
                ).replace(
                    b"__QWEN_STATUS__",
                    (
                        "Qwen está disponible con este servidor."
                        if qwen_agent is not None
                        else "Qwen no cargado; inicia con --use-model para habilitarlo."
                    ).encode("utf-8"),
                )
            else:
                self._send_json(404, {"error": "Ruta no encontrada."})
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(page)

        def do_POST(self) -> None:
            if not self._same_origin():
                self._send_json(403, {"error": "Origen no permitido."})
                return
            try:
                max_bytes = (
                    MAX_UPLOAD_REQUEST_BYTES
                    if self.path == "/api/documents/upload"
                    else MAX_REQUEST_BYTES
                )
                payload = self._read_json(max_bytes)
            except (ValueError, json.JSONDecodeError) as exc:
                self._send_json(400, {"error": str(exc)})
                return

            try:
                if self.path == "/api/start":
                    question = self._question(payload)
                    planner_name = payload.get("planner", "rules")
                    selected_agent = self._agent_for(planner_name)
                    result = selected_agent.start(question)
                    self._send_json(
                        200,
                        response_payload(result, selected_agent, question),
                    )
                    return
                elif self.path == "/api/resume":
                    thread_id = payload.get("thread_id")
                    approved = payload.get("approved")
                    if not isinstance(thread_id, str) or not thread_id:
                        raise ValueError("Falta el identificador de la solicitud pendiente.")
                    if not isinstance(approved, bool):
                        raise ValueError("La decisión de aprobación debe ser sí o no.")
                    planner_name = payload.get("planner", "rules")
                    selected_agent = self._agent_for(planner_name)
                    result = selected_agent.resume(
                        thread_id,
                        approved,
                    )
                    self._send_json(200, response_payload(result, selected_agent))
                    return
                elif self.path == "/api/documents/upload":
                    document = save_uploaded_document(
                        payload.get("filename"),
                        payload.get("title"),
                        payload.get("source"),
                        payload.get("source_url", ""),
                        payload.get("verified"),
                        payload.get("content"),
                    )
                    agent.reload_documents()
                    if qwen_agent is not None:
                        qwen_agent.reload_documents()
                    indexed = document.state in ALLOWED_STATES
                    self._send_json(
                        201,
                        {
                            "document": document_payload(document, indexed),
                            "message": (
                                "Documento guardado y añadido al índice."
                                if indexed
                                else "Documento guardado como no verificado; no se usa en respuestas."
                            ),
                        },
                    )
                    return
                elif self.path == "/api/compare":
                    if qwen_agent is None:
                        raise ValueError(
                            "Qwen no está cargado. Inicia el servidor con --use-model."
                        )
                    question = self._question(payload)
                    comparison = {
                        "rules": response_payload(
                            agent.handle(question, human_approved=False),
                            agent,
                            question,
                        ),
                        "qwen": response_payload(
                            qwen_agent.handle(question, human_approved=False),
                            qwen_agent,
                            question,
                        ),
                    }
                    self._send_json(
                        200,
                        {
                            "question": question,
                            "results": comparison,
                            "note": (
                                "Las acciones sensibles se deniegan en ambos "
                                "resultados de comparación."
                            ),
                        },
                    )
                    return
                elif self.path == "/api/evaluate":
                    planner_name = payload.get("planner", "rules")
                    evaluation = run_evaluation(self._agent_for(planner_name))
                    self._send_json(200, evaluation)
                    return
                else:
                    self._send_json(404, {"error": "Ruta no encontrada."})
                    return
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            except Exception as exc:
                self._send_json(
                    500,
                    {"error": f"No se pudo completar la acción: {exc}"},
                )
                return

        def log_message(self, _format: str, *_args: Any) -> None:
            return

    return Handler


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--use-model",
        action="store_true",
        help="carga Qwen local y habilita selector y comparación con reglas",
    )
    parser.add_argument("--port", type=int, default=8765, help="puerto local (por defecto 8765)")
    parser.add_argument("--max-steps", type=int, choices=range(1, 9), default=3)
    args = parser.parse_args(argv)
    try:
        agent = AtaneaAgent(RulePlanner(), max_steps=args.max_steps)
        qwen_agent = (
            AtaneaAgent(QwenPlanner(), max_steps=args.max_steps)
            if args.use_model
            else None
        )
        planner_label = "Reglas reproducibles"
        server = ThreadingHTTPServer(
            ("127.0.0.1", args.port),
            create_handler(agent, planner_label, qwen_agent),
        )
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        print(f"ATENEA no pudo iniciar la demo web: {exc}", file=sys.stderr)
        return 2

    print(f"ATENEA lista en http://127.0.0.1:{args.port}")
    print("Las solicitudes no se registran; las herramientas son simuladas.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando demo local.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())