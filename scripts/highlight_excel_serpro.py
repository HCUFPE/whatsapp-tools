#!/usr/bin/env python3
"""Highlight rows/cells in an AGHU Excel export that would be discarded or need
fixes before uploading to the SERPRO WhatsApp Campaign Module.

Checks the three hygiene/SERPRO/Meta rules on sheets ``cirurgias``,
``consultas``, and ``exames``:
1. ``NUM_TELEFONE`` null, landline, or invalid (expected: 55 + DDD(2) + 9 + 8 digits).
2. Duplicate ``NUM_TELEFONE`` within the same sheet (SERPRO overwrites variables).
3. ``ORIENTACOES`` with line breaks or rendered Meta template body > 1024 chars.

Usage:
    python scripts/highlight_excel_serpro.py caminho/arquivo.xlsx
    python scripts/highlight_excel_serpro.py caminho/arquivo.csv --clean-orientacoes
    python scripts/highlight_excel_serpro.py caminho/arquivo.xlsx -o saida.xlsx
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

MAX_BODY_CHARS = 1024

PHONE_RE = re.compile(r"^55\d{2}9\d{8}$")

# Styles for Excel highlighting
FILL_INVALID_PHONE = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
FONT_INVALID_PHONE = Font(color="9C0006", bold=True)

FILL_DUPLICATE_PHONE = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
FONT_DUPLICATE_PHONE = Font(color="9C6500", bold=True)

FILL_META_ISSUE = PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid")
FONT_META_ISSUE = Font(color="833C0C", bold=True)

FILL_ROW_ISSUE = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
FILL_ROW_DISCARD = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
FILL_ROW_ORANGE = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")

BODY_TEMPLATES: dict[str, str] = {
    "consultas": (
        "Sua consulta de {CONSULTA_ESPECIALIDADE} no(a) {HOSPITAL_NOME} está agendado para:\n\n"
        "Data: {DATA}\n"
        "Hora: {HORA}\n"
        "Endereço: {ENDERECO}\n"
        "Local: {LOCAL}\n\n"
        "{ORIENTACOES}\n\n"
        "Você confirma?"
    ),
    "exames": (
        "Seu exame {EXAME_NOME} no(a) {HOSPITAL_NOME} está agendado para:\n\n"
        "Data: {DATA}\n"
        "Hora: {HORA}\n"
        "Endereço: {ENDERECO}\n"
        "Local: {LOCAL}\n\n"
        "{ORIENTACOES}\n\n"
        "Você confirma?"
    ),
    "cirurgias": (
        "Sua cirurgia {CIRURGIA_NOME} no(a) {HOSPITAL_NOME} está agendada para:\n\n"
        "Data: {DATA}\n"
        "Hora: {HORA}\n"
        "Endereço: {ENDERECO}\n"
        "Local: {LOCAL}\n\n"
        "{ORIENTACOES}\n\n"
        "Você confirma?"
    ),
}


def cell_str(value: Any) -> str:
    """Convert an Excel cell value to a stripped string."""
    if value is None:
        return ""
    return str(value).strip()


def normalize_digits(raw_phone: Any) -> str:
    """Extract digits only from a raw cell value."""
    return re.sub(r"\D", "", cell_str(raw_phone))


def check_phone(raw_phone: Any) -> tuple[str, str | None]:
    """Validate phone against SERPRO standard (55 + DDD(2) + 9 + 8 digits).

    If a 12-digit mobile number is only missing the leading 9 after the DDD,
    inserts the 9 automatically and returns no error.
    Returns (digits_only, error_reason_or_none).
    """
    digits = normalize_digits(raw_phone)
    if not digits:
        return "", "TELEFONE INVÁLIDO: NUM_TELEFONE nulo/vazio"

    if not digits.startswith("55"):
        return digits, f"TELEFONE INVÁLIDO: telefone sem DDI 55 ({len(digits)} dígitos)"

    if len(digits) == 12:
        subscriber = digits[4:]
        if subscriber[0] in "2345":
            return digits, "TELEFONE INVÁLIDO: telefone fixo (12 dígitos)"
        return f"{digits[:4]}9{subscriber}", None

    if len(digits) == 13:
        if digits[4] != "9":
            return digits, "TELEFONE INVÁLIDO: 13 dígitos, mas não começa com 9 após o DDD"
        if not PHONE_RE.match(digits):
            return digits, "TELEFONE INVÁLIDO: formato inválido"
        return digits, None

    return digits, f"TELEFONE INVÁLIDO: tamanho inválido ({len(digits)} dígitos; esperado 13)"


def build_header_map(ws: openpyxl.worksheet.worksheet.Worksheet) -> dict[str, int]:
    """Map uppercase header names to 1-based column indices."""
    headers: dict[str, int] = {}
    for col_idx in range(1, ws.max_column + 1):
        val = cell_str(ws.cell(row=1, column=col_idx).value)
        if val:
            headers[val.upper()] = col_idx
    return headers


def get_row_dict(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    row_idx: int,
    headers: dict[str, int],
) -> dict[str, str]:
    """Read template-relevant fields for a row, supporting raw SQL and SERPRO headers."""
    def val(*names: str) -> str:
        for name in names:
            col = headers.get(name.upper())
            if col is not None:
                return cell_str(ws.cell(row=row_idx, column=col).value)
        return ""

    return {
        "HOSPITAL_NOME": val("HOSPITAL_NOME"),
        "CONSULTA_ESPECIALIDADE": val("CONSULTA_ESPECIALIDADE", "ESPECIALIDADE"),
        "EXAME_NOME": val("EXAME_NOME"),
        "CIRURGIA_NOME": val("CIRURGIA_NOME"),
        "DATA": val("DATA"),
        "HORA": val("HORA"),
        "ENDERECO": val("ENDERECO"),
        "LOCAL": val("LOCAL"),
        "ORIENTACOES": val("ORIENTACOES"),
    }


def process_sheet(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    sheet_key: str,
) -> dict[str, int]:
    """Validate and highlight rows/cells in one worksheet."""
    scripts_dir = str(Path(__file__).resolve().parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from clean_orientacoes import transform_hora

    stats = Counter(
        total=0,
        ok=0,
        invalid_phone=0,
        duplicate_phone=0,
        duplicate_same_spec=0,
        duplicate_diff_spec=0,
        meta_issue=0,
        hora_out_of_range=0,
    )
    headers = build_header_map(ws)

    phone_col = headers.get("NUM_TELEFONE")
    orient_col = headers.get("ORIENTACOES")
    hora_col = headers.get("HORA")

    status_col = headers.get("VALIDACAO_SERPRO")
    if status_col is None:
        status_col = ws.max_column + 1
        status_header = ws.cell(row=1, column=status_col, value="VALIDACAO_SERPRO")
        status_header.font = Font(bold=True)

    # Pass 1: collect phone occurrences and specialty values for duplicate detection
    phone_rows: dict[str, list[int]] = defaultdict(list)
    row_specs: dict[int, str] = {}
    spec_col = headers.get("CONSULTA_ESPECIALIDADE") or headers.get("ESPECIALIDADE")
    if phone_col is not None:
        for row_idx in range(2, ws.max_row + 1):
            digits, _ = check_phone(ws.cell(row=row_idx, column=phone_col).value)
            if digits:
                phone_rows[digits].append(row_idx)
                if spec_col is not None:
                    row_specs[row_idx] = cell_str(
                        ws.cell(row=row_idx, column=spec_col).value
                    ).casefold()

    body_template = BODY_TEMPLATES[sheet_key]

    # Pass 2: validate each row and apply highlights
    for row_idx in range(2, ws.max_row + 1):
        # Skip completely empty trailing rows
        if all(ws.cell(row=row_idx, column=c).value is None for c in range(1, status_col)):
            continue

        stats["total"] += 1
        reasons: list[str] = []
        discard_row = False
        has_any_issue = False
        hora_out_of_range = False

        # 0) HORA shift transformation & out-of-range check
        if hora_col is not None:
            hora_cell = ws.cell(row=row_idx, column=hora_col)
            new_hora, in_range = transform_hora(hora_cell.value)
            if in_range:
                hora_cell.value = new_hora
            else:
                hora_out_of_range = True
                stats["hora_out_of_range"] += 1
                has_any_issue = True
                reasons.append(
                    f"HORA FORA DO TURNO: '{cell_str(hora_cell.value)}' (mantido; esperado 07:00-12:59 ou 13:00-19:00)"
                )

        # 1) Phone validation
        phone_err: str | None = None
        digits = ""
        if phone_col is None:
            phone_err = "ERRO: coluna NUM_TELEFONE não encontrada"
        else:
            raw_phone_val = ws.cell(row=row_idx, column=phone_col).value
            digits, phone_err = check_phone(raw_phone_val)
            if phone_err is None and digits and digits != normalize_digits(raw_phone_val):
                ws.cell(row=row_idx, column=phone_col).value = digits

        if phone_err:
            reasons.append(phone_err)
            stats["invalid_phone"] += 1
            discard_row = True
            has_any_issue = True
            if phone_col is not None:
                c = ws.cell(row=row_idx, column=phone_col)
                c.fill = FILL_INVALID_PHONE
                c.font = FONT_INVALID_PHONE

        # 2) Duplicate phone check (within the same sheet)
        if digits and len(phone_rows.get(digits, [])) > 1:
            other_rows = [r for r in phone_rows[digits] if r != row_idx]
            stats["duplicate_phone"] += 1
            has_any_issue = True

            if spec_col is not None:
                my_spec = row_specs.get(row_idx, "")
                same_spec_rows = [r for r in other_rows if row_specs.get(r, "") == my_spec]
                diff_spec_rows = [r for r in other_rows if row_specs.get(r, "") != my_spec]

                if same_spec_rows:
                    reasons.append(
                        f"ERRO DUPLICADO: NUM_TELEFONE repetido com a mesma CONSULTA_ESPECIALIDADE na(s) linha(s) {same_spec_rows}"
                    )
                    stats["duplicate_same_spec"] += 1
                    discard_row = True
                    if phone_col is not None and not phone_err:
                        c = ws.cell(row=row_idx, column=phone_col)
                        c.fill = FILL_INVALID_PHONE
                        c.font = FONT_INVALID_PHONE

                if diff_spec_rows:
                    reasons.append(
                        f"AVISO DUPLICADO: NUM_TELEFONE repetido com CONSULTA_ESPECIALIDADE diferente na(s) linha(s) {diff_spec_rows} (separar campanhas)"
                    )
                    stats["duplicate_diff_spec"] += 1
                    if phone_col is not None and not phone_err and not same_spec_rows:
                        c = ws.cell(row=row_idx, column=phone_col)
                        c.fill = FILL_DUPLICATE_PHONE
                        c.font = FONT_DUPLICATE_PHONE
            else:
                reasons.append(f"DUPLICADO: NUM_TELEFONE repetido na(s) linha(s) {other_rows}")
                if phone_col is not None and not phone_err:
                    c = ws.cell(row=row_idx, column=phone_col)
                    c.fill = FILL_DUPLICATE_PHONE
                    c.font = FONT_DUPLICATE_PHONE

        # 3) ORIENTACOES line breaks & Meta 1024-char limit
        meta_flagged = False
        if orient_col is not None:
            raw_orient = ws.cell(row=row_idx, column=orient_col).value
            if raw_orient is not None and ("\n" in str(raw_orient) or "\r" in str(raw_orient)):
                reasons.append("CORRIGIR: ORIENTACOES contém quebras de linha")
                meta_flagged = True
                c = ws.cell(row=row_idx, column=orient_col)
                c.fill = FILL_META_ISSUE
                c.font = FONT_META_ISSUE

        row_dict = get_row_dict(ws, row_idx, headers)
        rendered_len = len(body_template.format(**row_dict))
        if rendered_len > MAX_BODY_CHARS:
            reasons.append(
                f"CORRIGIR: corpo da mensagem com {rendered_len} chars (limite Meta: {MAX_BODY_CHARS})"
            )
            meta_flagged = True
            if orient_col is not None:
                c = ws.cell(row=row_idx, column=orient_col)
                c.fill = FILL_META_ISSUE
                c.font = FONT_META_ISSUE

        if meta_flagged:
            stats["meta_issue"] += 1
            has_any_issue = True

        # Subtle row highlight for non-highlighted cells so the row stands out
        if has_any_issue:
            row_fill = (
                FILL_ROW_ORANGE
                if hora_out_of_range
                else (FILL_ROW_DISCARD if discard_row else FILL_ROW_ISSUE)
            )
            for col_idx in range(1, status_col):
                cell = ws.cell(row=row_idx, column=col_idx)
                if cell.fill is None or cell.fill.fill_type is None:
                    cell.fill = row_fill
        else:
            stats["ok"] += 1

        status_cell = ws.cell(
            row=row_idx,
            column=status_col,
            value=" | ".join(reasons) if reasons else "OK",
        )
        if hora_out_of_range:
            status_cell.fill = FILL_ROW_ORANGE
        elif discard_row:
            status_cell.fill = FILL_INVALID_PHONE
            status_cell.font = FONT_INVALID_PHONE
        elif has_any_issue:
            status_cell.fill = FILL_DUPLICATE_PHONE
            status_cell.font = FONT_DUPLICATE_PHONE

    format_sheet_as_table(ws, sheet_key)
    return dict(stats)


def format_sheet_as_table(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    sheet_key: str,
) -> None:
    """Apply Excel Table styling with filters, frozen header, and auto-fit columns."""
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

    # Auto-fit column widths (bounded so long text wraps neatly instead of stretching)
    col_widths: dict[int, int] = {}
    for col_idx in range(1, max_col + 1):
        header_val = cell_str(ws.cell(row=1, column=col_idx).value)
        max_len = len(header_val)
        for row_idx in range(2, max_row + 1):
            c = ws.cell(row=row_idx, column=col_idx)
            c.alignment = body_align
            val_str = cell_str(c.value)
            if val_str:
                longest_line = max(len(line) for line in val_str.splitlines())
                if longest_line > max_len:
                    max_len = longest_line
        width = max(12, min(max_len + 4, 55))
        col_widths[col_idx] = width
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # Adjust row height for wrapped content so lines are not clipped
    for row_idx in range(2, max_row + 1):
        max_lines = 1
        for col_idx in range(1, max_col + 1):
            val_str = cell_str(ws.cell(row=row_idx, column=col_idx).value)
            if not val_str:
                continue
            usable_w = max(col_widths[col_idx] - 2, 10)
            lines = sum(max(1, (len(line) + usable_w - 1) // usable_w) for line in val_str.splitlines())
            if lines > max_lines:
                max_lines = lines
        ws.row_dimensions[row_idx].height = max(18, min(max_lines * 15 + 4, 180))

    last_col_letter = get_column_letter(max_col)
    if max_row >= 2 and not ws.tables:
        safe_name = re.sub(r"[^A-Za-z0-9_]", "_", f"tbl_{sheet_key}")
        table = Table(displayName=safe_name, ref=f"A1:{last_col_letter}{max_row}")
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        ws.add_table(table)
    elif max_row == 1:
        ws.auto_filter.ref = f"A1:{last_col_letter}1"


def clean_sheet_orientacoes(ws: openpyxl.worksheet.worksheet.Worksheet) -> int:
    """Clean ORIENTACOES cells in-place on a worksheet before SERPRO validation."""
    scripts_dir = str(Path(__file__).resolve().parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from clean_orientacoes import clean_orientacoes

    headers = build_header_map(ws)
    orient_col = headers.get("ORIENTACOES")
    if orient_col is None:
        return 0

    changed = 0
    for row_idx in range(2, ws.max_row + 1):
        cell = ws.cell(row=row_idx, column=orient_col)
        if cell.value is None:
            continue
        original = str(cell.value)
        cleaned = clean_orientacoes(original, single_line=True)
        if cleaned != original:
            cell.value = cleaned
            changed += 1
    return changed


def export_rows_to_highlighted_excel(
    fieldnames: list[str],
    rows: list[dict[str, str]],
    sheet_key: str,
    output_path: Path,
) -> dict[str, int]:
    """Create a workbook from CSV rows, validate/highlight, and save as .xlsx."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_key
    ws.append(fieldnames)
    for col_idx in range(1, len(fieldnames) + 1):
        ws.cell(row=1, column=col_idx).font = Font(bold=True)

    for row in rows:
        ws.append([row.get(col, "") for col in fieldnames])

    stats = process_sheet(ws, sheet_key)
    wb.save(output_path)
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Destaca no Excel linhas/células que seriam descartadas ou precisam de ajuste para o SERPRO."
    )
    parser.add_argument("input_file", type=Path, help="Caminho do arquivo .xlsx ou .csv de entrada")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Caminho do .xlsx de saída (padrão: <nome>_highlighted.xlsx)",
    )
    parser.add_argument(
        "--clean-orientacoes",
        action="store_true",
        help="Limpa e padroniza a coluna ORIENTACOES antes de validar e destacar.",
    )
    parser.add_argument(
        "--flow",
        choices=("cirurgias", "consultas", "exames"),
        default=None,
        help="Fluxo quando a entrada é .csv (padrão: detectado pelo cabeçalho).",
    )
    args = parser.parse_args(argv)

    input_path: Path = args.input_file
    if not input_path.is_file():
        print(f"Erro: arquivo não encontrado: {input_path}", file=sys.stderr)
        return 1

    output_path: Path = (
        args.output
        if args.output is not None
        else input_path.with_name(f"{input_path.stem}_highlighted.xlsx")
    )

    if input_path.suffix.lower() == ".csv":
        scripts_dir = str(Path(__file__).resolve().parent)
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        from clean_orientacoes import (
            clean_orientacoes,
            infer_flow_from_headers,
            read_csv_rows,
        )

        fieldnames, rows, _, _ = read_csv_rows(input_path)
        flow = args.flow or infer_flow_from_headers(fieldnames)
        if args.clean_orientacoes:
            orient_col = next((h for h in fieldnames if h.strip().upper() == "ORIENTACOES"), None)
            if orient_col is not None:
                for row in rows:
                    row[orient_col] = clean_orientacoes(row.get(orient_col, ""), single_line=True)

        stats = export_rows_to_highlighted_excel(fieldnames, rows, flow, output_path)
        print(
            f"[{flow}] total={stats['total']} | ok={stats['ok']} | "
            f"tel_invalido={stats['invalid_phone']} | tel_duplicado={stats['duplicate_phone']} | "
            f"orientacoes_meta={stats['meta_issue']}"
        )
        print(f"Arquivo gerado com destaques: {output_path}")
        return 0

    wb = openpyxl.load_workbook(input_path)
    sheet_lookup = {name.strip().lower(): name for name in wb.sheetnames}

    found_any = False
    for key in ("cirurgias", "consultas", "exames"):
        actual_name = sheet_lookup.get(key)
        if actual_name is None:
            print(f"[AVISO] Planilha '{key}' não encontrada no arquivo.")
            continue
        found_any = True
        ws = wb[actual_name]
        if args.clean_orientacoes:
            clean_sheet_orientacoes(ws)
        stats = process_sheet(ws, key)
        print(
            f"[{actual_name}] total={stats['total']} | ok={stats['ok']} | "
            f"tel_invalido={stats['invalid_phone']} | tel_duplicado={stats['duplicate_phone']} | "
            f"orientacoes_meta={stats['meta_issue']}"
        )

    if not found_any:
        print("Erro: nenhuma das planilhas (cirurgias, consultas, exames) foi encontrada.", file=sys.stderr)
        return 1

    wb.save(output_path)
    print(f"Arquivo gerado com destaques: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
