"""Tests for scripts/ui_server.py."""

from __future__ import annotations

import base64
from pathlib import Path

import pytest

from ui_server import (
    _sanitize_filename,
    build_command_args,
    execute_run_request,
)


def test_sanitize_filename_blocks_traversal() -> None:
    assert _sanitize_filename("../../evil.csv") == "evil.csv"
    assert _sanitize_filename(r"C:\secret\folder\data.xlsx") == "data.xlsx"
    assert _sanitize_filename("..", default="fallback.csv") == "fallback.csv"


def test_build_command_args_rejects_unknown_or_internal_script(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Script não permitido"):
        build_command_args("rm_rf.py", tmp_path / "a.csv", {}, tmp_path)
    with pytest.raises(ValueError, match="Script não permitido"):
        build_command_args("highlight_excel_serpro.py", tmp_path / "a.csv", {}, tmp_path)


def test_build_command_args_for_all_scripts(tmp_path: Path) -> None:
    inp = tmp_path / "in.csv"
    src = tmp_path / "src.xlsx"

    argv_clean = build_command_args(
        "clean_orientacoes.py",
        inp,
        {"no_excel": True, "flow": "exames", "output": "out.csv"},
        tmp_path,
    )
    assert "--no-excel" in argv_clean
    assert "--flow" in argv_clean and "exames" in argv_clean
    assert "-o" in argv_clean and str(tmp_path / "out.csv") in argv_clean

    argv_val = build_command_args(
        "validate_csv.py",
        inp,
        {"fix": True, "flow": "f02", "pending_dir": "./pend", "department": "cardio"},
        tmp_path,
    )
    assert "--fix" in argv_val
    assert "--flow" in argv_val and "F02" in argv_val
    assert "--pending-dir" in argv_val and "./pend" in argv_val
    assert "--department" in argv_val and "cardio" in argv_val

    argv_resp = build_command_args(
        "process_respostas_serpro.py",
        inp,
        {"output": "resp.xlsx"},
        tmp_path,
        source_path=src,
    )
    assert "--source" in argv_resp and str(src) in argv_resp
    assert "-o" in argv_resp and str(tmp_path / "resp.xlsx") in argv_resp


def test_execute_run_request_clean_orientacoes_no_excel() -> None:
    csv_text = (
        "NOME;num_telefone;DATA;HORA;ORIENTACOES\n"
        "Maria Silva;5581999998888;15/12/2026;08:30;Jejum de 8 horas.\n"
    )
    b64 = base64.b64encode(csv_text.encode("utf-8")).decode("ascii")

    res = execute_run_request(
        {
            "script": "clean_orientacoes.py",
            "files": [{"name": "exames.csv", "content_base64": b64}],
            "options": {"no_excel": True, "flow": "exames"},
        }
    )

    assert res.exit_code == 0, res.stderr
    output_names = [o["name"] for o in res.outputs]
    assert "exames_limpo.csv" in output_names
