"""Testes para process_respostas_serpro.py."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import openpyxl

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import process_respostas_serpro as prs


def test_respostas_csv_without_source_preserves_original_columns_and_adds_new_cols(
    tmp_path: Path,
) -> None:
    resp_csv = tmp_path / "respostas.csv"
    resp_csv.write_text(
        '"phoneNumberId","campanhaId","etapaId","numTelefone","resposta","respostaFlow","dataResposta"\n'
        '"1203","camp-1","etapa-1","5581988026848","Confirmo","","03/12/2026 09:54:24"\n'
        '"1203","camp-1","etapa-1","5581995776666","Falar com HC-UFPE","{""motivo"":""duvida""}","03/12/2026 10:27:41"\n',
        encoding="utf-8",
    )

    out_xlsx = tmp_path / "saida.xlsx"
    assert prs.main([str(resp_csv), "-o", str(out_xlsx)]) == 0
    assert out_xlsx.is_file()

    wb = openpyxl.load_workbook(out_xlsx)
    ws = wb["respostas"]
    headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]
    assert headers == [
        "numTelefone",
        "resposta",
        "respostaFlow",
        "dataResposta",
        "CONSULTA_ESPECIALIDADE",
        "prontuario",
    ]
    assert ws.cell(row=2, column=1).value == "5581988026848"
    assert ws.cell(row=2, column=2).value == "Confirmo"
    assert ws.cell(row=2, column=3).value in ("", None)
    assert ws.cell(row=2, column=4).value == "03/12/2026 09:54:24"
    assert ws.cell(row=2, column=5).value in ("", None)
    assert ws.cell(row=2, column=6).value in ("", None)
    assert ws.cell(row=3, column=3).value == '{"motivo":"duvida"}'


def test_respostas_enriched_from_csv_and_xlsx_source(tmp_path: Path) -> None:
    resp_csv = tmp_path / "respostas.csv"
    resp_csv.write_text(
        '"phoneNumberId","campanhaId","etapaId","numTelefone","resposta","respostaFlow","dataResposta"\n'
        '"1203","camp-1","etapa-1","5581988026848","Confirmo","","03/12/2026 09:54:24"\n'
        '"1203","camp-1","etapa-1","5581995776666","Concordo","","03/12/2026 10:02:54"\n',
        encoding="utf-8",
    )

    source_csv = tmp_path / "consultas.csv"
    with source_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["num_telefone", "PRONTUARIO", "PACIENTE_NOME", "CONSULTA_ESPECIALIDADE"],
        )
        writer.writeheader()
        writer.writerow({
            "num_telefone": "5581988026848",
            "PRONTUARIO": "1234567",
            "PACIENTE_NOME": "Teste 1",
            "CONSULTA_ESPECIALIDADE": "Cardiologia",
        })
        writer.writerow({
            "num_telefone": "558195776666",  # 12 digits without leading 9
            "PRONTUARIO": "7654321",
            "PACIENTE_NOME": "Teste 2",
            "CONSULTA_ESPECIALIDADE": "Ortopedia",
        })

    out_csv_src = tmp_path / "out_csv_src.xlsx"
    assert prs.main([str(resp_csv), "--source", str(source_csv), "-o", str(out_csv_src)]) == 0

    wb = openpyxl.load_workbook(out_csv_src)
    ws = wb["respostas"]
    assert ws.cell(row=2, column=5).value == "Cardiologia"
    assert ws.cell(row=2, column=6).value == "1234567"
    assert ws.cell(row=3, column=5).value == "Ortopedia"
    assert ws.cell(row=3, column=6).value == "7654321"

    # Also test XLSX source
    source_xlsx = tmp_path / "consultas.xlsx"
    wb_src = openpyxl.Workbook()
    ws_src = wb_src.active
    ws_src.title = "consultas"
    ws_src.append(["num_telefone", "PRONTUARIO", "CONSULTA_ESPECIALIDADE"])
    ws_src.append(["5581988026848", 998877, "Neurologia"])
    wb_src.save(source_xlsx)

    out_xlsx_src = tmp_path / "out_xlsx_src.xlsx"
    assert prs.main([str(resp_csv), "--source", str(source_xlsx), "-o", str(out_xlsx_src)]) == 0

    wb2 = openpyxl.load_workbook(out_xlsx_src)
    ws2 = wb2["respostas"]
    assert ws2.cell(row=2, column=5).value == "Neurologia"
    assert ws2.cell(row=2, column=6).value == "998877"
    assert ws2.cell(row=3, column=5).value in ("", None)
    assert ws2.cell(row=3, column=6).value in ("", None)


def test_reference_directory_files_process_cleanly(tmp_path: Path) -> None:
    ref_dir = tmp_path / "reference"
    ref_dir.mkdir()
    (ref_dir / "respostas_lote_1.csv").write_text(
        '"phoneNumberId","campanhaId","etapaId","numTelefone","resposta","respostaFlow","dataResposta"\n'
        '"1203","camp-1","etapa-1","5581988026848","Confirmo","","03/12/2026 09:54:24"\n',
        encoding="utf-8",
    )
    (ref_dir / "respostas_lote_2.csv").write_text(
        '"phoneNumberId","campanhaId","etapaId","numTelefone","resposta","respostaFlow","dataResposta"\n'
        '"1203","camp-2","etapa-2","5581995776666","Não poderei ir","","03/12/2026 10:15:00"\n',
        encoding="utf-8",
    )
    out_xlsx = tmp_path / "ref_respostas.xlsx"
    assert prs.main([str(ref_dir), "-o", str(out_xlsx)]) == 0
    wb = openpyxl.load_workbook(out_xlsx)
    ws = wb["respostas"]
    assert ws.max_row == 3
    headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]
    assert headers == prs.OUTPUT_COLUMNS
