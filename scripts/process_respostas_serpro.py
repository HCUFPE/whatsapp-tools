#!/usr/bin/env python3
"""Converte CSV(s) de respostas da campanha SERPRO em .xlsx enriquecido.

Recebe um arquivo CSV (ou pasta de CSVs) exportado pelo módulo de campanhas do
SERPRO (como os arquivos em ``reference/``) e gera um arquivo ``.xlsx`` contendo
os valores originais de:
- ``numTelefone``
- ``resposta``
- ``respostaFlow``
- ``dataResposta``

E adiciona as colunas:
- ``CONSULTA_ESPECIALIDADE``
- ``prontuario``

Quando um arquivo de origem do AGHU (CSV ou XLSX) é informado via ``--source``,
as colunas ``CONSULTA_ESPECIALIDADE`` e ``prontuario`` são preenchidas a partir
do cruzamento pelo número de telefone (``numTelefone`` <-> ``num_telefone``).

Uso:
    python scripts/process_respostas_serpro.py reference/arquivo.csv
    python scripts/process_respostas_serpro.py reference/arquivo.csv --source consultas_limpo.csv
    python scripts/process_respostas_serpro.py reference/ --source consultas.xlsx -o saida.xlsx
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from clean_orientacoes import detect_delimiter, detect_encoding_and_read

OUTPUT_COLUMNS = [
    "numTelefone",
    "resposta",
    "respostaFlow",
    "dataResposta",
    "CONSULTA_ESPECIALIDADE",
    "prontuario",
]

_PHONE_CANDIDATES = ("numtelefone", "num_telefone", "telefone", "celular", "whatsapp", "fone")
_SPEC_CANDIDATES = ("consulta_especialidade", "especialidade", "exame_nome", "cirurgia_nome")
_PRONTUARIO_CANDIDATES = ("prontuario",)


def _digits_only(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\D", "", str(value))


def _phone_lookup_keys(raw_phone: Any) -> list[str]:
    """Return candidate normalized phone keys for matching 12/13-digit BR numbers."""
    digits = _digits_only(raw_phone)
    if not digits:
        return []
    keys = [digits]
    if not digits.startswith("55") and len(digits) in (10, 11):
        keys.append("55" + digits)
    expanded = list(keys)
    for k in keys:
        if k.startswith("55") and len(k) == 12 and k[4] not in "2345":
            expanded.append(f"{k[:4]}9{k[4:]}")
        elif k.startswith("55") and len(k) == 13 and k[4] == "9":
            expanded.append(f"{k[:4]}{k[5:]}")
    # Preserve order while deduplicating
    return list(dict.fromkeys(expanded))


def _find_col(headers: list[str], candidates: tuple[str, ...]) -> str | None:
    lower_map = {h.strip().lower(): h for h in headers if h}
    for cand in candidates:
        if cand in lower_map:
            return lower_map[cand]
    return None


def load_source_lookup(source_path: Path) -> dict[str, tuple[str, str]]:
    """Load phone -> (CONSULTA_ESPECIALIDADE, prontuario) from a CSV or XLSX file."""
    rows: list[dict[str, Any]] = []
    headers: list[str] = []

    if source_path.suffix.lower() == ".xlsx":
        wb = openpyxl.load_workbook(source_path, read_only=True, data_only=True)
        try:
            for ws in wb.worksheets:
                ws_rows = list(ws.iter_rows(values_only=True))
                if not ws_rows:
                    continue
                ws_headers = [str(c).strip() if c is not None else "" for c in ws_rows[0]]
                if not any(ws_headers):
                    continue
                if not headers:
                    headers = ws_headers
                for raw_r in ws_rows[1:]:
                    if all(v is None for v in raw_r):
                        continue
                    row_dict = {
                        ws_headers[idx]: ("" if raw_r[idx] is None else str(raw_r[idx]).strip())
                        for idx in range(min(len(ws_headers), len(raw_r)))
                        if ws_headers[idx]
                    }
                    rows.append(row_dict)
        finally:
            wb.close()
    else:
        text, _ = detect_encoding_and_read(source_path)
        delimiter = detect_delimiter(text)
        reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
        headers = list(reader.fieldnames or [])
        rows = [{k: (v or "").strip() for k, v in r.items() if k is not None} for r in reader]

    phone_col = _find_col(headers, _PHONE_CANDIDATES)
    if phone_col is None:
        return {}

    spec_col = _find_col(headers, _SPEC_CANDIDATES)
    pront_col = _find_col(headers, _PRONTUARIO_CANDIDATES)

    specs_by_key: dict[str, list[str]] = defaultdict(list)
    pronts_by_key: dict[str, list[str]] = defaultdict(list)

    for row in rows:
        keys = _phone_lookup_keys(row.get(phone_col, ""))
        if not keys:
            continue
        spec_val = row.get(spec_col, "").strip() if spec_col else ""
        pront_val = row.get(pront_col, "").strip() if pront_col else ""
        for k in keys:
            if spec_val and spec_val not in specs_by_key[k]:
                specs_by_key[k].append(spec_val)
            if pront_val and pront_val not in pronts_by_key[k]:
                pronts_by_key[k].append(pront_val)

    lookup: dict[str, tuple[str, str]] = {}
    all_keys = set(specs_by_key.keys()) | set(pronts_by_key.keys())
    for k in all_keys:
        lookup[k] = (
            " / ".join(specs_by_key.get(k, [])),
            " / ".join(pronts_by_key.get(k, [])),
        )
    return lookup


def read_serpro_responses(csv_paths: list[Path]) -> list[dict[str, str]]:
    """Read one or more SERPRO response CSVs keeping original field values."""
    records: list[dict[str, str]] = []
    for path in csv_paths:
        text, _ = detect_encoding_and_read(path)
        delimiter = detect_delimiter(text)
        reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
        headers = list(reader.fieldnames or [])
        header_lookup = {h.strip().lower(): h for h in headers if h}

        def _get(row: dict[str, str], col_name: str) -> str:
            actual = header_lookup.get(col_name.lower())
            if actual is None:
                return ""
            val = row.get(actual)
            return "" if val is None else val

        for row in reader:
            records.append(
                {
                    "numTelefone": _get(row, "numTelefone"),
                    "resposta": _get(row, "resposta"),
                    "respostaFlow": _get(row, "respostaFlow"),
                    "dataResposta": _get(row, "dataResposta"),
                    "CONSULTA_ESPECIALIDADE": _get(row, "CONSULTA_ESPECIALIDADE"),
                    "prontuario": _get(row, "prontuario"),
                }
            )
    return records


def enrich_and_export_xlsx(
    csv_paths: list[Path],
    output_path: Path,
    *,
    source_path: Path | None = None,
) -> tuple[int, int]:
    """Read SERPRO response CSV(s), enrich with source data if provided, and save XLSX.

    Returns (total_rows, matched_rows).
    """
    records = read_serpro_responses(csv_paths)
    lookup = load_source_lookup(source_path) if source_path is not None else {}

    matched = 0
    for rec in records:
        if lookup:
            for key in _phone_lookup_keys(rec["numTelefone"]):
                if key in lookup:
                    spec_val, pront_val = lookup[key]
                    if spec_val:
                        rec["CONSULTA_ESPECIALIDADE"] = spec_val
                    if pront_val:
                        rec["prontuario"] = pront_val
                    matched += 1
                    break

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "respostas"
    ws.append(OUTPUT_COLUMNS)

    for rec in records:
        ws.append([rec[col] for col in OUTPUT_COLUMNS])

    _format_worksheet(ws)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    return len(records), matched


def _format_worksheet(ws: openpyxl.worksheet.worksheet.Worksheet) -> None:
    """Apply clean table formatting, frozen header, and auto-fit column widths."""
    max_row = ws.max_row
    max_col = ws.max_column
    if max_row < 1 or max_col < 1:
        return

    ws.freeze_panes = "A2"
    ws.views.sheetView[0].showGridLines = True

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    header_align = Alignment(horizontal="left", vertical="center", wrap_text=False)
    body_align = Alignment(horizontal="left", vertical="top", wrap_text=True)

    for col_idx in range(1, max_col + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
    ws.row_dimensions[1].height = 24

    for col_idx in range(1, max_col + 1):
        header_val = str(ws.cell(row=1, column=col_idx).value or "")
        max_len = len(header_val)
        for row_idx in range(2, max_row + 1):
            c = ws.cell(row=row_idx, column=col_idx)
            c.alignment = body_align
            val_str = str(c.value or "")
            if val_str:
                longest = max(len(line) for line in val_str.splitlines())
                if longest > max_len:
                    max_len = longest
        ws.column_dimensions[get_column_letter(col_idx)].width = max(14, min(max_len + 4, 55))

    last_col_letter = get_column_letter(max_col)
    if max_row >= 2:
        table = Table(displayName="tbl_respostas", ref=f"A1:{last_col_letter}{max_row}")
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        ws.add_table(table)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Converte CSV(s) de respostas SERPRO em .xlsx com CONSULTA_ESPECIALIDADE e prontuario."
    )
    parser.add_argument(
        "input_path",
        type=Path,
        help="Arquivo CSV de respostas SERPRO ou pasta contendo arquivos CSV.",
    )
    parser.add_argument(
        "-s",
        "--source",
        type=Path,
        default=None,
        help="CSV ou XLSX de origem (AGHU) para preencher CONSULTA_ESPECIALIDADE e prontuario via telefone.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Caminho do arquivo .xlsx de saída.",
    )
    args = parser.parse_args(argv)

    target: Path = args.input_path
    if target.is_dir():
        csv_paths = sorted(p for p in target.iterdir() if p.is_file() and p.suffix.lower() == ".csv")
        if not csv_paths:
            print(f"Erro: nenhum arquivo .csv encontrado em {target}", file=sys.stderr)
            return 1
        out_path = args.output or (target / "respostas_consolidadas.xlsx")
    elif target.is_file():
        csv_paths = [target]
        out_path = args.output or target.with_name(f"{target.stem}_respostas.xlsx")
    else:
        print(f"Erro: arquivo ou pasta não encontrado: {target}", file=sys.stderr)
        return 1

    if args.source is not None and not args.source.is_file():
        print(f"Erro: arquivo de origem não encontrado: {args.source}", file=sys.stderr)
        return 1

    total, matched = enrich_and_export_xlsx(
        csv_paths,
        out_path,
        source_path=args.source,
    )
    print(f"XLSX gerado: {out_path} (linhas={total}, correspondencias_origem={matched})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
