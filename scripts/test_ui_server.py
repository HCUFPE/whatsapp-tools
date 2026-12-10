"""Tests for scripts/ui_server.py."""

from __future__ import annotations

import base64
from pathlib import Path

import pytest

from ui_server import (
    _sanitize_filename,
    build_command_args,
    discover_sql_templates,
    execute_run_request,
    execute_sql_template,
    load_db_config,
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


def test_discover_sql_templates_finds_templates() -> None:
    templates = discover_sql_templates()
    ids = [t["id"] for t in templates]
    assert "templates/T02_confirma_consulta_3d.sql" in ids
    assert "consultas.sql" in ids


def test_load_db_config_reads_env_and_validates(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for var in ("DB_HOST", "PGHOST", "DB_NAME", "PGDATABASE", "DB_USER", "PGUSER", "DB_PASSWORD", "PGPASSWORD"):
        monkeypatch.delenv(var, raising=False)

    empty_env = tmp_path / ".env.empty"
    empty_env.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="Configuração de banco incompleta"):
        load_db_config(empty_env)

    valid_env = tmp_path / ".env"
    valid_env.write_text(
        "DB_HOST=10.0.0.5\nDB_PORT=5433\nDB_NAME=dbaghu\nDB_USER=ro_user\nDB_PASSWORD=secret\n",
        encoding="utf-8",
    )
    cfg = load_db_config(valid_env)
    assert cfg["host"] == "10.0.0.5"
    assert cfg["port"] == 5433
    assert cfg["dbname"] == "dbaghu"
    assert cfg["user"] == "ro_user"
    assert cfg["password"] == "secret"


def test_execute_sql_template_writes_temp_csv(tmp_path: Path) -> None:
    sql_dir = tmp_path / "consultas"
    tpl_dir = sql_dir / "templates"
    tpl_dir.mkdir(parents=True)
    (tpl_dir / "T03_confirma_exame_3d.sql").write_text("SELECT 1;", encoding="utf-8")

    env_file = tmp_path / ".env"
    env_file.write_text(
        "DB_HOST=localhost\nDB_NAME=dbaghu\nDB_USER=ro\nDB_PASSWORD=pw\n",
        encoding="utf-8",
    )

    class _FakeCursor:
        description = [("NOME",), ("num_telefone",), ("ORIENTACOES",)]

        def execute(self, sql: str) -> None:
            self.sql = sql

        def fetchall(self) -> list[tuple[str, ...]]:
            return [("João", "5581999998888", "Jejum 8h")]

        def __enter__(self) -> "_FakeCursor":
            return self

        def __exit__(self, *args: object) -> None:
            return None

    class _FakeConn:
        def __init__(self) -> None:
            self.readonly = False

        def set_session(self, readonly: bool = False) -> None:
            self.readonly = readonly

        def cursor(self) -> _FakeCursor:
            return _FakeCursor()

        def close(self) -> None:
            return None

    fake_conn = _FakeConn()
    res = execute_sql_template(
        "templates/T03_confirma_exame_3d.sql",
        sql_dir=sql_dir,
        env_path=env_file,
        connect_fn=lambda **kwargs: fake_conn,
    )

    assert fake_conn.readonly is True
    assert res["row_count"] == 1
    assert res["flow_hint"] == "exames"
    csv_path = Path(res["csv_path"])
    assert csv_path.is_file()
    content = csv_path.read_text(encoding="utf-8")
    assert "NOME,num_telefone,ORIENTACOES" in content
    assert "João,5581999998888,Jejum 8h" in content

    with pytest.raises(ValueError, match="Template SQL inválido"):
        execute_sql_template("../secret.sql", sql_dir=sql_dir, env_path=env_file)
