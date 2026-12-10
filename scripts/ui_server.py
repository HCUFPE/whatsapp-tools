"""Lightweight local HTTP server for the whatsapp-tools static UI.

Serves ``ui/index.html`` and exposes ``/api/health``, ``/api/run``, and
``/api/download/<job_id>/<filename>`` using only the Python standard library.
"""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any
from urllib.parse import quote, unquote
import uuid
import webbrowser

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
UI_DIR = REPO_ROOT / "ui"

ALLOWED_SCRIPTS: dict[str, dict[str, Any]] = {
    "clean_orientacoes.py": {
        "supports_dir": True,
        "flows": {"exames", "consultas", "cirurgias"},
    },
    "validate_csv.py": {
        "supports_dir": False,
        "flows": {"F01", "F02", "F03", "F04"},
    },
    "process_respostas_serpro.py": {
        "supports_dir": True,
        "flows": set(),
    },
}

_JOBS_LOCK = threading.Lock()
_JOBS: dict[str, Path] = {}


@dataclass(frozen=True)
class RunResult:
    """Result of executing a whatsapp-tools script."""

    exit_code: int
    command: str
    stdout: str
    stderr: str
    duration_ms: int
    job_id: str
    outputs: list[dict[str, Any]]


def _sanitize_filename(raw_name: str, default: str = "input.csv") -> str:
    """Return a safe single-component filename without directory traversal."""
    name = Path(raw_name.replace("\\", "/")).name.strip()
    if not name or name in {".", ".."}:
        return default
    return name


def _save_uploaded_files(
    files: list[dict[str, Any]],
    dest_dir: Path,
) -> list[Path]:
    """Decode base64-encoded uploaded files into ``dest_dir``."""
    saved: list[Path] = []
    for idx, item in enumerate(files):
        name = _sanitize_filename(str(item.get("name", f"file_{idx}.csv")))
        content_b64 = item.get("content_base64", "")
        if not isinstance(content_b64, str):
            raise ValueError(f"Conteúdo inválido para o arquivo {name}.")
        raw_bytes = base64.b64decode(content_b64, validate=True)
        target = dest_dir / name
        target.write_bytes(raw_bytes)
        saved.append(target)
    return saved


def _resolve_output_arg(raw_output: str, job_dir: Path) -> str:
    """Resolve an optional output path; relative names stay inside ``job_dir``."""
    candidate = Path(raw_output.strip())
    if candidate.is_absolute():
        return str(candidate)
    return str(job_dir / _sanitize_filename(raw_output, default="output"))


def build_command_args(
    script_name: str,
    input_path: Path,
    options: dict[str, Any],
    job_dir: Path,
    source_path: Path | None = None,
) -> list[str]:
    """Build a safe ``argv`` list for the requested script and options."""
    if script_name not in ALLOWED_SCRIPTS:
        raise ValueError(f"Script não permitido: {script_name}")

    script_path = SCRIPTS_DIR / script_name
    argv: list[str] = [sys.executable, str(script_path), str(input_path)]
    spec = ALLOWED_SCRIPTS[script_name]

    if script_name == "clean_orientacoes.py":
        output = str(options.get("output") or "").strip()
        excel = str(options.get("excel") or "").strip()
        no_excel = bool(options.get("no_excel", False))
        flow = str(options.get("flow") or "").strip()

        if output and not input_path.is_dir():
            argv.extend(["-o", _resolve_output_arg(output, job_dir)])
        if no_excel:
            argv.append("--no-excel")
        elif excel and not input_path.is_dir():
            argv.extend(["--excel", _resolve_output_arg(excel, job_dir)])
        if flow:
            if flow not in spec["flows"]:
                raise ValueError(f"Fluxo inválido para {script_name}: {flow}")
            argv.extend(["--flow", flow])

    elif script_name == "validate_csv.py":
        fix = bool(options.get("fix", False))
        pending_dir = str(options.get("pending_dir") or "").strip()
        department = str(options.get("department") or "").strip()
        flow = str(options.get("flow") or "").strip().upper()

        if fix:
            argv.append("--fix")
        if pending_dir:
            argv.extend(["--pending-dir", pending_dir])
        if department:
            argv.extend(["--department", department])
        if flow:
            if flow not in spec["flows"]:
                raise ValueError(f"Fluxo inválido para {script_name}: {flow}")
            argv.extend(["--flow", flow])

    elif script_name == "process_respostas_serpro.py":
        output = str(options.get("output") or "").strip()
        if source_path is not None:
            argv.extend(["--source", str(source_path)])
        if output:
            argv.extend(["-o", _resolve_output_arg(output, job_dir)])

    return argv


def _collect_outputs(job_id: str, job_dir: Path, uploaded_names: set[str], fix_applied: bool) -> list[dict[str, Any]]:
    """List downloadable output files produced inside ``job_dir``."""
    outputs: list[dict[str, Any]] = []
    for entry in sorted(job_dir.iterdir()):
        if not entry.is_file():
            continue
        # Skip raw uploaded inputs unless --fix modified the CSV in-place.
        if entry.name in uploaded_names and not fix_applied:
            continue
        outputs.append(
            {
                "name": entry.name,
                "size": entry.stat().st_size,
                "url": f"/api/download/{job_id}/{quote(entry.name)}",
            }
        )
    return outputs


def execute_run_request(payload: dict[str, Any]) -> RunResult:
    """Validate payload, materialize uploaded files, and run the script."""
    script_name = str(payload.get("script") or "").strip()
    if script_name not in ALLOWED_SCRIPTS:
        raise ValueError(f"Script inválido ou não permitido: {script_name!r}")

    options = payload.get("options") or {}
    if not isinstance(options, dict):
        raise ValueError("Campo 'options' deve ser um objeto JSON.")

    local_input = str(payload.get("local_input_path") or "").strip()
    uploaded_files = payload.get("files") or []
    if not isinstance(uploaded_files, list):
        raise ValueError("Campo 'files' deve ser uma lista.")

    job_id = uuid.uuid4().hex[:12]
    job_dir = Path(tempfile.mkdtemp(prefix=f"whatsapp_ui_{job_id}_"))
    with _JOBS_LOCK:
        _JOBS[job_id] = job_dir

    uploaded_names: set[str] = set()
    if local_input:
        input_path = Path(local_input)
    elif uploaded_files:
        saved = _save_uploaded_files(uploaded_files, job_dir)
        uploaded_names = {p.name for p in saved}
        if len(saved) == 1:
            input_path = saved[0]
        elif ALLOWED_SCRIPTS[script_name]["supports_dir"]:
            input_path = job_dir
        else:
            raise ValueError(
                f"O script {script_name} aceita apenas 1 arquivo por execução."
            )
    else:
        raise ValueError("Envie um arquivo ou informe um caminho local.")

    source_path: Path | None = None
    local_source = str(payload.get("local_source_path") or "").strip()
    source_file = payload.get("source_file")
    if local_source:
        source_path = Path(local_source)
    elif isinstance(source_file, dict) and source_file.get("content_base64"):
        src_dir = job_dir / "_source"
        src_dir.mkdir(exist_ok=True)
        saved_src = _save_uploaded_files([source_file], src_dir)
        source_path = saved_src[0]

    argv = build_command_args(
        script_name=script_name,
        input_path=input_path,
        options=options,
        job_dir=job_dir,
        source_path=source_path,
    )

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"

    started = time.perf_counter()
    proc = subprocess.run(
        argv,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    duration_ms = int((time.perf_counter() - started) * 1000)

    fix_applied = script_name == "validate_csv.py" and bool(options.get("fix", False))
    outputs = _collect_outputs(job_id, job_dir, uploaded_names, fix_applied=fix_applied)

    return RunResult(
        exit_code=proc.returncode,
        command=subprocess.list2cmdline(argv),
        stdout=proc.stdout,
        stderr=proc.stderr,
        duration_ms=duration_ms,
        job_id=job_id,
        outputs=outputs,
    )


class UIRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler serving the static UI and script execution API."""

    server_version = "WhatsAppToolsUI/1.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Keep console output clean; only log errors if needed.
        return

    def _send_json(self, status: int, data: dict[str, Any]) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, download_name: str | None = None) -> None:
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        data = path.read_bytes()
        mime, _ = mimetypes.guess_type(str(path))
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        if download_name:
            self.send_header(
                "Content-Disposition",
                f'attachment; filename="{_sanitize_filename(download_name)}"',
            )
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        path_only = self.path.split("?", 1)[0]

        if path_only in {"/", "/index.html"}:
            self._send_file(UI_DIR / "index.html")
            return

        if path_only in {"/styles.css", "/app.js"}:
            self._send_file(UI_DIR / path_only.lstrip("/"))
            return

        if path_only == "/api/health":
            self._send_json(
                HTTPStatus.OK,
                {"ok": True, "repo_root": str(REPO_ROOT), "scripts": sorted(ALLOWED_SCRIPTS)},
            )
            return

        if path_only.startswith("/api/download/"):
            rest = path_only[len("/api/download/") :]
            parts = rest.split("/", 1)
            if len(parts) != 2:
                self.send_error(HTTPStatus.BAD_REQUEST, "Invalid download path")
                return
            job_id, raw_name = parts[0], unquote(parts[1])
            safe_name = _sanitize_filename(raw_name, default="")
            with _JOBS_LOCK:
                job_dir = _JOBS.get(job_id)
            if job_dir is None or not safe_name:
                self.send_error(HTTPStatus.NOT_FOUND, "Job or file not found")
                return
            self._send_file(job_dir / safe_name, download_name=safe_name)
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self) -> None:  # noqa: N802
        path_only = self.path.split("?", 1)[0]
        if path_only != "/api/run":
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Content-Length inválido."})
            return

        if length <= 0 or length > 50 * 1024 * 1024:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"error": "Tamanho da requisição inválido (máximo 50 MB)."},
            )
            return

        try:
            raw_body = self.rfile.read(length)
            payload = json.loads(raw_body.decode("utf-8"))
            result = execute_run_request(payload)
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return
        except Exception as exc:  # pragma: no cover - defensive fallback
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})
            return

        self._send_json(
            HTTPStatus.OK,
            {
                "exit_code": result.exit_code,
                "command": result.command,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "duration_ms": result.duration_ms,
                "job_id": result.job_id,
                "outputs": result.outputs,
            },
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Inicia a interface web local para executar os scripts do whatsapp-tools."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Endereço de escuta (padrão: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Porta HTTP (padrão: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="Não abrir o navegador automaticamente")
    args = parser.parse_args(argv)

    server = ThreadingHTTPServer((args.host, args.port), UIRequestHandler)
    url = f"http://{args.host}:{args.port}/"
    print(f"WhatsApp Tools UI ativo em: {url}")
    print("Pressione Ctrl+C para encerrar.")

    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
