#!/usr/bin/env python3
"""Unit tests for scripts/validate_csv.py."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from validate_csv import main, validate_and_fix_csv


class TestValidateCsv(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmpdir.name)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_f01_read_only_does_not_modify_file(self) -> None:
        csv_path = self.tmp_path / "consulta.csv"
        original = (
            "num_telefone;HOSPITAL_NOME;PACIENTE_NOME;CONSULTA_ESPECIALIDADE;DATA;HORA;ENDERECO;LOCAL;ORIENTACOES;TELEFONE_CONTATO\n"
            "(61) 98765-4321;HOSPITAL UNIVERSITÁRIO DE BRASÍLIA;JOÃO DA SILVA;CARDIOLOGIA;2026-10-02;13:30:00;SGAN 605 - DF;SALA 402;;(61) 2028-5000\n"
        )
        csv_path.write_text(original, encoding="utf-8")

        result = validate_and_fix_csv(csv_path, apply_fix=False)

        self.assertEqual(result.flow_id, "F01")
        self.assertEqual(csv_path.read_text(encoding="utf-8"), original)
        self.assertTrue(any("ALL CAPS" in i.message for i in result.issues))
        self.assertTrue(any("normalized" in i.message for i in result.issues))

    def test_f01_fix_updates_in_place_without_extra_files(self) -> None:
        csv_path = self.tmp_path / "consulta.csv"
        original = (
            "num_telefone;HOSPITAL_NOME;PACIENTE_NOME;CONSULTA_ESPECIALIDADE;DATA;HORA;ENDERECO;LOCAL;ORIENTACOES;TELEFONE_CONTATO\n"
            "(61) 98765-4321;HOSPITAL UNIVERSITÁRIO DE BRASÍLIA;JOÃO DA SILVA;CARDIOLOGIA;2026-10-02;13:30:00;SGAN 605 - ASA NORTE, DF;SALA 402;APROVEITE!!;(61) 2028-5000\n"
        )
        csv_path.write_text(original, encoding="utf-8")

        result = validate_and_fix_csv(csv_path, apply_fix=True)

        self.assertEqual(result.flow_id, "F01")
        # Ensure no new file was created
        self.assertEqual(list(self.tmp_path.iterdir()), [csv_path])

        fixed_content = csv_path.read_text(encoding="utf-8")
        self.assertIn('"5561987654321"', fixed_content)
        self.assertIn('"João da Silva"', fixed_content)
        self.assertIn('"Hospital Universitário de Brasília"', fixed_content)
        self.assertIn('"02/10/2026"', fixed_content)
        self.assertIn('"13:00"', fixed_content)
        self.assertIn('"SGAN 605 - Asa Norte, DF"', fixed_content)
        # Marketing trigger still reported as unfixed warning
        self.assertTrue(
            any("marketing trigger" in i.message and not i.fixed for i in result.issues)
        )

    def test_f03_chirurgia_and_unfixable_warnings(self) -> None:
        csv_path = self.tmp_path / "cirurgia.csv"
        content = (
            '"num_telefone","HOSPITAL_NOME","PACIENTE_NOME","DATA","HORA","ENDERECO","LOCAL","ORIENTACOES","TELEFONE_CONTATO","CIRURGIA_NOME"\n'
            '"556132550000","Hospital HU","Maria Souza","10/11/2026","08:00","Rua A","Bloco B","CPF 123.456.789-00 https://example.com","(61) 3255-0000","Ortopedia"\n'
            '"556132550000","Hospital HU","Maria Souza","10/11/2026","09:00","Rua A","Bloco B","Diagnóstico positivo","(61) 3255-0000","Cardíaca"\n'
        )
        csv_path.write_text(content, encoding="utf-8")

        result = validate_and_fix_csv(csv_path, apply_fix=False)

        self.assertEqual(result.flow_id, "F03")
        messages = [i.message for i in result.issues]
        self.assertTrue(any("landline (fixo)" in m for m in messages))
        self.assertTrue(any("Duplicate num_telefone" in m for m in messages))
        self.assertTrue(any("CPF" in m for m in messages))
        self.assertTrue(any("URL" in m for m in messages))
        self.assertTrue(any("sensitive clinical term" in m for m in messages))

    def test_f04_disponibilidade_and_unknown_header(self) -> None:
        csv_f04 = self.tmp_path / "disp.csv"
        csv_f04.write_text(
            '"num_telefone","HOSPITAL_NOME","PACIENTE_NOME","DATA","TELEFONE_CONTATO"\n'
            '"5561999998888","Hospital HU","Ana Lima","27/10/2026","(61) 3255-0000"\n',
            encoding="utf-8",
        )
        res_f04 = validate_and_fix_csv(csv_f04, apply_fix=False)
        self.assertEqual(res_f04.flow_id, "F04")
        self.assertEqual(res_f04.issues, [])

        csv_bad = self.tmp_path / "bad.csv"
        csv_bad.write_text("col1,col2\n1,2\n", encoding="utf-8")
        res_bad = validate_and_fix_csv(csv_bad, apply_fix=False)
        self.assertIsNone(res_bad.flow_id)
        self.assertTrue(any(i.severity == "ERROR" for i in res_bad.issues))

    def test_cli_pending_dir_promotion(self) -> None:
        csv_path = self.tmp_path / "clean_f04.csv"
        csv_path.write_text(
            "num_telefone;HOSPITAL_NOME;PACIENTE_NOME;DATA;TELEFONE_CONTATO\n"
            "(61) 99999-8888;HOSPITAL HU;ANA LIMA;2026-10-27;(61) 3255-0000\n",
            encoding="utf-8",
        )
        pending_dir = self.tmp_path / "pending"
        exit_code = main(
            [str(csv_path), "--fix", "--pending-dir", str(pending_dir), "--department", "cardiologia"]
        )
        self.assertEqual(exit_code, 0)
        promoted = pending_dir / "cardiologia" / "clean_f04.csv"
        self.assertTrue(promoted.exists())

        # Unfixable warning (landline) should NOT promote
        csv_warn = self.tmp_path / "landline_f04.csv"
        csv_warn.write_text(
            '"num_telefone","HOSPITAL_NOME","PACIENTE_NOME","DATA","TELEFONE_CONTATO"\n'
            '"556132550000","Hospital HU","Ana Lima","27/10/2026","(61) 3255-0000"\n',
            encoding="utf-8",
        )
        exit_warn = main(
            [str(csv_warn), "--fix", "--pending-dir", str(pending_dir), "--department", "cardiologia"]
        )
        self.assertEqual(exit_warn, 1)
        self.assertFalse((pending_dir / "cardiologia" / "landline_f04.csv").exists())

    def test_cli_explicit_flow_flag_structures_csv(self) -> None:
        csv_path = self.tmp_path / "raw_aghu_f01.csv"
        csv_path.write_text(
            "PRONTUARIO;ESPECIALIDADE;PACIENTE_NOME;TELEFONE;HOSPITAL_NOME;DATA;HORA;ENDERECO;LOCAL;TELEFONE_CONTATO\n"
            "12345;CARDIOLOGIA;JOÃO DA SILVA;(61) 98765-4321;HOSPITAL HU;2026-10-02;13:30:00;SGAN 605 - DF;SALA 402;(61) 2028-5000\n",
            encoding="utf-8",
        )

        exit_code = main([str(csv_path), "--F01", "--fix"])
        self.assertEqual(exit_code, 0)

        lines = csv_path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(
            lines[0],
            '"num_telefone","HOSPITAL_NOME","PACIENTE_NOME","CONSULTA_ESPECIALIDADE","DATA","HORA","ENDERECO","LOCAL","ORIENTACOES","TELEFONE_CONTATO"',
        )
        self.assertEqual(
            lines[1],
            '"5561987654321","Hospital HU","João da Silva","Cardiologia","02/10/2026","13:00","SGAN 605 - DF","Sala 402","Sem orientações adicionais","(61) 2028-5000"',
        )

    def test_explicit_flow_missing_mandatory_column_errors(self) -> None:
        csv_path = self.tmp_path / "missing_col.csv"
        csv_path.write_text(
            "num_telefone,HOSPITAL_NOME,PACIENTE_NOME\n"
            "5561987654321,Hospital HU,Ana Lima\n",
            encoding="utf-8",
        )

        exit_code = main([str(csv_path), "--F04"])
        self.assertEqual(exit_code, 1)

        res = validate_and_fix_csv(csv_path, apply_fix=False, flow_id="F04")
        self.assertEqual(res.flow_id, "F04")
        self.assertTrue(any(i.severity == "ERROR" and "DATA" in i.message for i in res.issues))

    def test_orientacoes_empty_or_dash_replaced(self) -> None:
        csv_path = self.tmp_path / "orientacoes_dash.csv"
        csv_path.write_text(
            '"num_telefone","HOSPITAL_NOME","PACIENTE_NOME","CONSULTA_ESPECIALIDADE","DATA","HORA","ENDERECO","LOCAL","ORIENTACOES","TELEFONE_CONTATO"\n'
            '"5561987654321","Hospital HU","João da Silva","Cardiologia","02/10/2026","13:30","SGAN 605 - DF","Sala 402","-","(61) 2028-5000"\n'
            '"5561987654322","Hospital HU","Maria Silva","Cardiologia","02/10/2026","14:00","SGAN 605 - DF","Sala 402","","(61) 2028-5000"\n'
            '"5561987654323","Hospital HU","José Silva","Cardiologia","02/10/2026","15:00","SGAN 605 - DF","Sala 402","\'-.", "(61) 2028-5000"\n',
            encoding="utf-8",
        )

        exit_code = main([str(csv_path), "--F01", "--fix"])
        self.assertEqual(exit_code, 0)

        lines = csv_path.read_text(encoding="utf-8").splitlines()
        self.assertIn('"Sem orientações adicionais"', lines[1])
        self.assertIn('"Sem orientações adicionais"', lines[2])
        self.assertIn('"Sem orientações adicionais"', lines[3])

    def test_explicit_invalid_flow_errors(self) -> None:
        csv_path = self.tmp_path / "any.csv"
        csv_path.write_text("col1\nval1\n", encoding="utf-8")
        res = validate_and_fix_csv(csv_path, apply_fix=False, flow_id="F99")
        self.assertTrue(any(i.severity == "ERROR" and "Unknown flow" in i.message for i in res.issues))

    def test_hora_shift_transformation_and_out_of_range(self) -> None:
        csv_path = self.tmp_path / "hora_shifts.csv"
        csv_path.write_text(
            '"num_telefone","HOSPITAL_NOME","PACIENTE_NOME","CONSULTA_ESPECIALIDADE","DATA","HORA","ENDERECO","LOCAL","ORIENTACOES","TELEFONE_CONTATO"\n'
            '"5561987654321","Hospital HU","João da Silva","Cardiologia","02/10/2026","7:00","SGAN 605 - DF","Sala 402","Sem orientações adicionais","(61) 2028-5000"\n'
            '"5561987654322","Hospital HU","Maria Silva","Cardiologia","02/10/2026","12:59","SGAN 605 - DF","Sala 402","Sem orientações adicionais","(61) 2028-5000"\n'
            '"5561987654323","Hospital HU","José Silva","Cardiologia","02/10/2026","19:00","SGAN 605 - DF","Sala 402","Sem orientações adicionais","(61) 2028-5000"\n'
            '"5561987654324","Hospital HU","Ana Silva","Cardiologia","02/10/2026","06:59","SGAN 605 - DF","Sala 402","Sem orientações adicionais","(61) 2028-5000"\n'
            '"5561987654325","Hospital HU","Pedro Silva","Cardiologia","02/10/2026","19:01","SGAN 605 - DF","Sala 402","Sem orientações adicionais","(61) 2028-5000"\n',
            encoding="utf-8",
        )

        res = validate_and_fix_csv(csv_path, apply_fix=True)
        lines = csv_path.read_text(encoding="utf-8").splitlines()
        self.assertIn('"07:00"', lines[1])
        self.assertIn('"07:00"', lines[2])
        self.assertIn('"13:00"', lines[3])
        self.assertIn('"06:59"', lines[4])
        self.assertIn('"19:01"', lines[5])
        self.assertTrue(any("06:59" in i.message and "outside" in i.message for i in res.issues))
        self.assertTrue(any("19:01" in i.message and "outside" in i.message for i in res.issues))


if __name__ == "__main__":
    unittest.main()
