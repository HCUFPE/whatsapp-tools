"""Testes para clean_orientacoes.py e integração com highlight_excel_serpro.py."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import openpyxl

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import clean_orientacoes as co
import highlight_excel_serpro as hes


def test_jejum_priority_longest_wins() -> None:
    raw = (
        "Este exame não necessita de jejum.\n"
        "Não necessita jejum\n"
        "Este exame necessita de jejum de 4 horas.\n"
        "Necessário jejum de 8 horas\n"
        "É necessário jejum de 12 horas.\n"
        "Recomendamos jejum de 12 horas. REALIZAR OU NÃO O JEJUM DE ACORDO COM A ORIENTAÇÃO MÉDICA.\n"
    )
    cleaned = co.clean_orientacoes(raw)
    assert cleaned == "Necessário jejum de 12 horas."
    assert "\n" not in cleaned
    assert "\r" not in cleaned


def test_hybrid_line_preserves_medication_instruction() -> None:
    raw = (
        "Este exame não necessita de jejum. Informar os medicamentos em uso.\n"
        "Necessita jejum por 12 horas antes do horário da coleta.\n"
    )
    cleaned = co.clean_orientacoes(raw)
    assert cleaned == "Necessário jejum de 12 horas. Informar os medicamentos em uso."


def test_removes_internal_requester_noise() -> None:
    raw = (
        "Caso, haja o exame Clearance de Creatininina é imprescindível informar o peso e altura do paciente.\n"
        "O exame TGP terá um tempo mínimo de 24h para ser solicitado novamente. Esta é uma medida que visa estimular o uso racional de exames em nossa instituição.\n"
        "Senhor solicitante, após a solicitação deste exame, por favor encaminhe seu paciente para a Unidade de Coleta laboratorial.\n"
        "Instruir o paciente quanto à pertinência de realizar o exame no estado em jejum ou alimentado.\n"
        "Não necessita jejum.\n"
        "Coleta realizada, preferencialmente, pela manhã.\n"
    )
    cleaned = co.clean_orientacoes(raw)
    assert cleaned == "Não necessita de jejum. Coleta realizada, preferencialmente, pela manhã."


def test_deduplicates_biotina_and_fixes_typos() -> None:
    raw = (
        "Informar medicamentos utilizados nos últimos 30 dias, em especial hormônios tireoidianos, amiodarona e glicocorticóides.\n"
        "Informar medicamentos utilizados nos últimos 30 dias, em especial hormônios tireoidianos, amiodarona e glicocorticóides. Suspender o uso de suplementos com biotina, 3 dias antes da coleta deste exame.\n"
        "Antes da coleta, fazer higene íntima.\n"
        "Ao fechar o frasco certificar-se de que a tampa está bem fehada para evitar perda do material.\n"
    )
    cleaned = co.clean_orientacoes(raw)
    assert cleaned.count("Informar medicamentos utilizados nos últimos 30 dias") == 1
    assert "Suspender o uso de suplementos com biotina, 3 dias antes" in cleaned
    assert "higiene íntima" in cleaned
    assert "bem fechada" in cleaned


def test_end_to_end_csv_to_cleaned_csv_and_highlighted_excel(tmp_path: Path) -> None:
    csv_in = tmp_path / "exames.csv"
    rows = [
        {
            "NUM_TELEFONE": "5581987654321",
            "HOSPITAL_NOME": "HC-UFPE",
            "EXAME_NOME": "GLICOSE",
            "DATA": "25/11/2026",
            "HORA": "07:00",
            "ENDERECO": "Av. Prof. Moraes Rego, 1235",
            "LOCAL": "Laboratório",
            "ORIENTACOES": "Não necessita jejum.\nÉ necessário jejum de 12 horas.\nSenhor solicitante, teste.",
        },
        {
            "NUM_TELEFONE": "558132221111",  # fixo (12 dígitos) -> DESCARTAR
            "HOSPITAL_NOME": "HC-UFPE",
            "EXAME_NOME": "URINA",
            "DATA": "25/11/2026",
            "HORA": "08:00",
            "ENDERECO": "Av. Prof. Moraes Rego, 1235",
            "LOCAL": "Laboratório",
            "ORIENTACOES": "Não necessita jejum.",
        },
    ]
    with csv_in.open("w", encoding="cp1252", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";")
        writer.writeheader()
        writer.writerows(rows)

    csv_out = tmp_path / "exames_limpo.csv"
    xlsx_out = tmp_path / "exames_highlighted.xlsx"
    rc = co.main([str(csv_in), "-o", str(csv_out), "--excel", str(xlsx_out)])
    assert rc == 0
    assert csv_out.is_file()
    assert xlsx_out.is_file()

    # Confirma CSV limpo em UTF-8 sem quebras de linha em ORIENTACOES
    with csv_out.open("r", encoding="utf-8", newline="") as f:
        out_rows = list(csv.DictReader(f))
    assert out_rows[0]["ORIENTACOES"] == "Necessário jejum de 12 horas."
    assert out_rows[1]["ORIENTACOES"] == "Não necessita de jejum."

    # Confirma Excel destacado com coluna VALIDACAO_SERPRO e formatação de tabela
    wb = openpyxl.load_workbook(xlsx_out)
    ws = wb["exames"]
    headers = hes.build_header_map(ws)
    status_col = headers["VALIDACAO_SERPRO"]
    assert ws.cell(row=2, column=status_col).value == "OK"
    status_row3 = str(ws.cell(row=3, column=status_col).value)
    assert "TELEFONE INVÁLIDO: telefone fixo" in status_row3
    assert "DESCARTAR" not in status_row3
    assert len(ws.tables) == 1
    assert ws.freeze_panes == "A2"
    assert ws.column_dimensions["A"].width >= 12


def test_adds_missing_nine_digit_without_error(tmp_path: Path) -> None:
    csv_in = tmp_path / "celular_sem_9.csv"
    with csv_in.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["NUM_TELEFONE", "HOSPITAL_NOME", "EXAME_NOME", "DATA", "HORA", "ENDERECO", "LOCAL", "ORIENTACOES"],
        )
        writer.writeheader()
        writer.writerow({
            "NUM_TELEFONE": "558187654321",
            "HOSPITAL_NOME": "HC-UFPE",
            "EXAME_NOME": "TSH",
            "DATA": "25/11/2026",
            "HORA": "07:00",
            "ENDERECO": "Av. Prof. Moraes Rego, 1235",
            "LOCAL": "Lab",
            "ORIENTACOES": "Não necessita jejum.",
        })

    csv_out = tmp_path / "celular_sem_9_limpo.csv"
    xlsx_out = tmp_path / "celular_sem_9_highlighted.xlsx"
    assert co.main([str(csv_in), "-o", str(csv_out), "--excel", str(xlsx_out)]) == 0

    with csv_out.open("r", encoding="utf-8", newline="") as f:
        out_rows = list(csv.DictReader(f))
    assert out_rows[0]["NUM_TELEFONE"] == "5581987654321"

    wb = openpyxl.load_workbook(xlsx_out)
    ws = wb["exames"]
    headers = hes.build_header_map(ws)
    assert str(ws.cell(row=2, column=headers["NUM_TELEFONE"]).value) == "5581987654321"
    assert ws.cell(row=2, column=headers["VALIDACAO_SERPRO"]).value == "OK"


def test_highlight_excel_serpro_accepts_csv_with_clean_flag(tmp_path: Path) -> None:
    csv_in = tmp_path / "entrada.csv"
    with csv_in.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "NUM_TELEFONE",
                "HOSPITAL_NOME",
                "EXAME_NOME",
                "DATA",
                "HORA",
                "ENDERECO",
                "LOCAL",
                "ORIENTACOES",
            ],
        )
        writer.writeheader()
        writer.writerow(
            {
                "NUM_TELEFONE": "5581987654321",
                "HOSPITAL_NOME": "HC-UFPE",
                "EXAME_NOME": "TSH",
                "DATA": "25/11/2026",
                "HORA": "07:00",
                "ENDERECO": "Av. Prof. Moraes Rego, 1235",
                "LOCAL": "Laboratório",
                "ORIENTACOES": "Não necessita jejum.\nÉ necessário jejum de 12 horas.",
            }
        )

    xlsx_out = tmp_path / "saida.xlsx"
    rc = hes.main([str(csv_in), "--clean-orientacoes", "-o", str(xlsx_out)])
    assert rc == 0
    wb = openpyxl.load_workbook(xlsx_out)
    ws = wb["exames"]
    headers = hes.build_header_map(ws)
    assert ws.cell(row=2, column=headers["ORIENTACOES"]).value == "Necessário jejum de 12 horas."
    assert ws.cell(row=2, column=headers["VALIDACAO_SERPRO"]).value == "OK"


def test_directory_batch_processing(tmp_path: Path) -> None:
    for name in ("T02_7d.csv", "T03_7d.csv"):
        p = tmp_path / name
        with p.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["NUM_TELEFONE", "HOSPITAL_NOME", "EXAME_NOME", "DATA", "HORA", "ENDERECO", "LOCAL", "ORIENTACOES"],
            )
            writer.writeheader()
            writer.writerow({
                "NUM_TELEFONE": "5581987654321",
                "HOSPITAL_NOME": "HC-UFPE",
                "EXAME_NOME": "TSH",
                "DATA": "25/11/2026",
                "HORA": "07:00",
                "ENDERECO": "Av. Prof. Moraes Rego, 1235",
                "LOCAL": "Lab",
                "ORIENTACOES": "Não necessita jejum.",
            })

    rc = co.main([str(tmp_path)])
    assert rc == 0
    assert (tmp_path / "T02_7d_limpo.csv").is_file()
    assert (tmp_path / "T02_7d_highlighted.xlsx").is_file()
    assert (tmp_path / "T03_7d_limpo.csv").is_file()
    assert (tmp_path / "T03_7d_highlighted.xlsx").is_file()


def test_empty_or_placeholder_orientacoes_returns_default(tmp_path: Path) -> None:
    for val in (None, "", "   ", "-", "-.", "'-", "'-."):
        assert co.clean_orientacoes(val) == "Sem orientações adicionais"
    assert co.clean_orientacoes("Senhor solicitante, apenas ruído.") == "Sem orientações adicionais"

    csv_in = tmp_path / "sem_orientacoes.csv"
    with csv_in.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["NUM_TELEFONE", "HOSPITAL_NOME", "EXAME_NOME", "DATA", "HORA", "ENDERECO", "LOCAL"],
        )
        writer.writeheader()
        writer.writerow({
            "NUM_TELEFONE": "5581987654321",
            "HOSPITAL_NOME": "HC-UFPE",
            "EXAME_NOME": "TSH",
            "DATA": "25/11/2026",
            "HORA": "07:00",
            "ENDERECO": "Av. Prof. Moraes Rego, 1235",
            "LOCAL": "Lab",
        })

    csv_out = tmp_path / "sem_orientacoes_limpo.csv"
    assert co.main([str(csv_in), "-o", str(csv_out), "--no-excel"]) == 0
    with csv_out.open("r", encoding="utf-8", newline="") as f:
        out_rows = list(csv.DictReader(f))
    assert out_rows[0]["ORIENTACOES"] == "Sem orientações adicionais"
