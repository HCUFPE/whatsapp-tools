#!/usr/bin/env python3
"""Limpeza e padronização pós-extração do campo ORIENTACOES (AGHU -> SERPRO/Meta).

Regras aplicadas:
1. Remove ruídos internos/administrativos destinados ao médico solicitante ou equipe
   (intervalo mínimo de solicitação, recados ao solicitante, protocolos de diluição,
   artefatos de tabulação do AGHU etc.).
2. Resolve conflitos de jejum aplicando a regra de maior tempo exigido
   (12h > 8h > 4h > sem jejum), preservando regras específicas por idade/turno
   quando não há jejum de 12h predominante.
3. Separa frases híbridas (ex.: jejum + informar medicamentos em uso) antes de
   resolver o jejum, evitando perda de instruções úteis.
4. Corrige erros de digitação recorrentes e remove duplicidades semânticas
   (ex.: Urina 24h em bloco único vs. 8 linhas, biotina/medicamentos sobrepostos).
5. Formata em linha única (sem quebras de linha), conforme exigência da Meta/SERPRO.

Uso:
    python scripts/clean_orientacoes.py caminho/arquivo.csv
    python scripts/clean_orientacoes.py caminho/arquivo.csv -o limpo.csv --excel revisao.xlsx
    python scripts/clean_orientacoes.py caminho/arquivo.csv --no-excel
"""

from __future__ import annotations

import argparse
import csv
import datetime
import io
import re
import sys
from pathlib import Path
from typing import Any

DEFAULT_ORIENTACOES = "Sem orientações adicionais"
EMPTY_ORIENTACOES_VALUES = {"", "-", "-.", "'-", "'-."}

# Padrões de linhas internas / administrativas que não devem ir para o paciente.
_NOISE_PATTERNS: tuple[str, ...] = (
    r"terá um tempo mínimo de \d+\s*h para ser solicitado novamente",
    r"^Senhor solicitante\b",
    r"^Instruir o paciente quanto à pertinência",
    r"^Discriminar o horário em que deseja",
    r"^SOLICITADO SE HOUVER OS RESULTADOS",
    r"^CASO FOR SOLICITADO PARA CONTO?LE PÓS CIRURGICO",
    r"^Caso,?\s*haja o exame Clearance de Creatininina",
    r"^Solicitar a data da última menstruação\b",
    r"^Perguntar ao paciente se usou na última semana",
    r"^Colocar no tubo de colheita\b",
    r"^Comunicar a secretária do posto\b",
    r"^Amostra será enviada para Laboratório de Apoio\b",
    r"^Paciente\s*[<>]\s*12\s*anos:",
    r"^Orientar o paciente que será solicitado repouso\b",
    r"^Para realizar a coleta o paciente deverá ter feito repouso\b",
    r"^ORIENTAÇÕES DO EXAME:$",
    r"^\.+$",
)
_NOISE_RE = re.compile("|".join(_NOISE_PATTERNS), re.IGNORECASE)

# Pequenas correções de digitação recorrentes na base do AGHU.
_TYPO_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("higene íntima", "higiene íntima"),
    ("higene intima", "higiene íntima"),
    ("bem fehada", "bem fechada"),
    ("beh fehada", "bem fechada"),
    ("trasnretal", "transretal"),
    ("CONTOLE PÓS CIRURGICO", "CONTROLE PÓS CIRÚRGICO"),
)

_JEJUM_12_RE = re.compile(
    r"jejum\s+(?:de|por)\s+12\s*horas|12\s*horas\s+de\s+jejum", re.IGNORECASE
)
_JEJUM_8_RE = re.compile(
    r"jejum\s+(?:de|por|mínimo\s+de)\s+8\s*horas|8\s*horas\s+de\s+jejum", re.IGNORECASE
)
_JEJUM_4_RE = re.compile(
    r"jejum\s+(?:de|por)\s+4\s*horas|4\s*horas\s+de\s+jejum", re.IGNORECASE
)
_NO_JEJUM_RE = re.compile(
    r"(?:não\s+(?:necessita|precisa)\s+(?:de\s+)?jejum)", re.IGNORECASE
)
_AGE_OR_SHIFT_JEJUM_RE = re.compile(
    r"^(?:Crianças\s+(?:até|acima)|Este exame necessita de 8 horas de jejum para a coleta da manhã)",
    re.IGNORECASE,
)

_HORA_COLON_RE = re.compile(r"^(\d{1,2}):(\d{2})(?::(\d{2}))?$")
_HORA_H_RE = re.compile(r"^(\d{1,2})[hH](\d{2})?$")


def parse_hora_hm(value: Any) -> tuple[int, int] | None:
    """Extrai (hora, minuto) de string ou datetime/time, ou None se inválido."""
    if isinstance(value, (datetime.datetime, datetime.time)):
        return value.hour, value.minute
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    m = _HORA_COLON_RE.match(s)
    if m:
        hh, mm = int(m.group(1)), int(m.group(2))
        ss = int(m.group(3)) if m.group(3) is not None else 0
        if 0 <= hh <= 23 and 0 <= mm <= 59 and 0 <= ss <= 59:
            return hh, mm
        return None
    m_h = _HORA_H_RE.match(s)
    if m_h:
        hh = int(m_h.group(1))
        mm = int(m_h.group(2)) if m_h.group(2) is not None else 0
        if 0 <= hh <= 23 and 0 <= mm <= 59:
            return hh, mm
        return None
    return None


def transform_hora(value: Any) -> tuple[Any, bool]:
    """Padroniza HORA por turno: 07:00-12:59 -> '07:00', 13:00-19:00 -> '13:00'.

    Valores fora dessas duas faixas (ou inválidos) são mantidos como estão.
    Retorna (valor_resultante, dentro_da_faixa).
    """
    hm = parse_hora_hm(value)
    if hm is None:
        return value, False
    total_minutes = hm[0] * 60 + hm[1]
    if 7 * 60 <= total_minutes <= 12 * 60 + 59:
        return "07:00", True
    if 13 * 60 <= total_minutes <= 19 * 60:
        return "13:00", True
    return value, False


def _normalize_line(raw_line: str) -> str:
    """Remove sufixo de tabulação do AGHU, colapsa espaços e corrige typos."""
    line = raw_line.split("\t")[0]
    line = re.sub(r"\s+", " ", line).strip()
    for wrong, right in _TYPO_REPLACEMENTS:
        if wrong in line:
            line = line.replace(wrong, right)
    return line


def _ensure_period(sentence: str) -> str:
    """Garante pontuação final adequada ao concatenar frases em linha única."""
    s = sentence.strip()
    if not s:
        return ""
    if s[-1] in ".!?:":
        return s
    return f"{s}."


def _dedupe_urina_24h(lines: list[str]) -> list[str]:
    """Colapsa duplicidades da instrução de Urina 24h (bloco único vs. 8 linhas)."""
    has_full_block = any(
        "1. Ao levantar pela manhã" in l and "8. Todo o volume urinário" in l
        for l in lines
    )
    if not has_full_block:
        return lines

    step_prefix_re = re.compile(
        r"^(?:[1-8]\.\s+(?:Ao levantar|A partir desse momento|Armazene toda|"
        r"Se a quantidade de urina|Na manhã do dia seguinte|Encerrar a coleta|"
        r"Durante as 24 horas|Todo o volume urinário)|e guardado em refrigerador, entre as micções;)",
        re.IGNORECASE,
    )
    filtered: list[str] = []
    seen_full = False
    for l in lines:
        if "1. Ao levantar pela manhã" in l and "8. Todo o volume urinário" in l:
            if not seen_full:
                filtered.append(l)
                seen_full = True
            continue
        if step_prefix_re.match(l):
            continue
        filtered.append(l)
    return filtered


def _dedupe_semantic_overlaps(lines: list[str]) -> list[str]:
    """Remove versões mais curtas quando uma instrução mais completa já está presente."""
    joined_low = "\n".join(lines).lower()

    has_meds_and_biotina = (
        "informar medicamentos utilizados nos últimos 30 dias" in joined_low
        and "suspender o uso de suplementos com biotina, 3 dias antes" in joined_low
    )
    has_full_higiene_urina = (
        "antes da coleta, fazer higiene íntima. armazenar a urina em frasco apropriado"
        in joined_low
    )

    result: list[str] = []
    for l in lines:
        low = l.lower()
        if has_meds_and_biotina:
            if low.rstrip(".") == (
                "informar medicamentos utilizados nos últimos 30 dias, "
                "em especial hormônios tireoidianos, amiodarona e glicocorticóides"
            ):
                continue
            if low.rstrip(".") == (
                "suspender o uso de suplementos com biotina 72 horas antes da coleta"
            ):
                continue
        if has_full_higiene_urina and low.rstrip(".") in {
            "antes da coleta, fazer higiene íntima",
            "ao fechar o frasco certificar-se de que a tampa está bem fechada para evitar perda do material",
            "utilizar frasco apropriado para coletar a amostra de urina",
        }:
            continue
        result.append(l)
    return result


def clean_orientacoes(text: str | None, *, single_line: bool = True) -> str:
    """Limpa e padroniza o campo ORIENTACOES de um agendamento de exame.

    Args:
        text: Conteúdo bruto da coluna ``ORIENTACOES``.
        single_line: Se ``True`` (padrão), junta as frases em uma única linha
            separada por espaço (requisito da Meta/SERPRO).

    Returns:
        Texto limpo, deduplicado e sem conflitos de jejum.
    """
    if not text or text.strip() in EMPTY_ORIENTACOES_VALUES:
        return DEFAULT_ORIENTACOES

    raw_lines = [_normalize_line(l) for l in text.splitlines()]
    lines = [l for l in raw_lines if l and not _NOISE_RE.search(l)]

    max_jejum: int | None = None
    specific_jejum_lines: list[str] = []
    other_lines: list[str] = []

    for l in lines:
        low = l.lower()

        # Frase híbrida comum no AGHU: separa a parte de medicamentos antes de tratar jejum.
        if "este exame não necessita de jejum. informar os medicamentos em uso." in low:
            if max_jejum is None:
                max_jejum = 0
            other_lines.append("Informar os medicamentos em uso.")
            continue

        if _AGE_OR_SHIFT_JEJUM_RE.match(l):
            max_jejum = max(max_jejum or 0, 8)
            specific_jejum_lines.append(l)
            continue

        if _JEJUM_12_RE.search(l):
            max_jejum = max(max_jejum or 0, 12)
            continue

        if _JEJUM_8_RE.search(l):
            max_jejum = max(max_jejum or 0, 8)
            continue

        if _JEJUM_4_RE.search(l):
            max_jejum = max(max_jejum or 0, 4)
            continue

        if _NO_JEJUM_RE.search(l):
            if max_jejum is None:
                max_jejum = 0
            continue

        other_lines.append(l)

    other_lines = _dedupe_urina_24h(other_lines)
    other_lines = _dedupe_semantic_overlaps(other_lines)

    final_lines: list[str] = []
    if max_jejum is not None:
        if max_jejum >= 12:
            final_lines.append("Necessário jejum de 12 horas.")
        elif specific_jejum_lines:
            final_lines.extend(specific_jejum_lines)
        elif max_jejum > 0:
            final_lines.append(f"Necessário jejum de {max_jejum} horas.")
        else:
            final_lines.append("Não necessita de jejum.")

    seen: set[str] = {re.sub(r"[\s.]+$", "", fl.lower()) for fl in final_lines}
    for l in other_lines:
        clean_l = l.lstrip("- ").strip() if single_line else l
        key = re.sub(r"[\s.]+$", "", clean_l.lower())
        if key and key not in seen:
            seen.add(key)
            final_lines.append(clean_l)

    if not final_lines:
        return DEFAULT_ORIENTACOES

    if single_line:
        return " ".join(_ensure_period(l) for l in final_lines if l)
    return "\n".join(final_lines)


def detect_encoding_and_read(path: Path) -> tuple[str, str]:
    """Lê um arquivo CSV tentando os encodings comuns de exportação."""
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace"), "latin-1"


def detect_delimiter(text: str) -> str:
    """Detecta delimitador ',' ou ';' a partir do cabeçalho."""
    first_line = text.splitlines()[0] if text else ""
    if ";" in first_line and "," not in first_line:
        return ";"
    if "," in first_line and ";" not in first_line:
        return ","
    if ";" not in first_line and "," not in first_line:
        return ","
    try:
        dialect = csv.Sniffer().sniff(first_line, delimiters=",;")
        return dialect.delimiter
    except csv.Error:
        return ";" if first_line.count(";") > first_line.count(",") else ","


def read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]], str, str]:
    """Carrega cabeçalho, linhas, encoding e delimitador de um CSV."""
    text, encoding = detect_encoding_and_read(path)
    delimiter = detect_delimiter(text)
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
    fieldnames = list(reader.fieldnames or [])
    rows = [{k: v for k, v in row.items() if k is not None} for row in reader]
    return fieldnames, rows, encoding, delimiter


def write_csv_rows(
    path: Path,
    fieldnames: list[str],
    rows: list[dict[str, str]],
    *,
    delimiter: str = ",",
) -> None:
    """Grava CSV em UTF-8 sem BOM pronto para o módulo de campanhas."""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames,
            delimiter=delimiter,
            quoting=csv.QUOTE_MINIMAL,
            extrasaction="ignore",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def infer_flow_from_headers(fieldnames: list[str]) -> str:
    """Infere o tipo de fluxo ('exames', 'consultas' ou 'cirurgias') pelos cabeçalhos."""
    upper = {h.strip().upper() for h in fieldnames}
    if "EXAME_NOME" in upper:
        return "exames"
    if "CIRURGIA_NOME" in upper:
        return "cirurgias"
    if "CONSULTA_ESPECIALIDADE" in upper or "ESPECIALIDADE" in upper:
        return "consultas"
    return "exames"


def process_file(
    input_path: Path,
    *,
    output_csv: Path | None = None,
    excel_path: Path | None = None,
    no_excel: bool = False,
    flow: str | None = None,
) -> int:
    """Processa um único arquivo CSV: limpa ORIENTACOES e gera CSV + Excel destacado."""
    fieldnames, rows, encoding, delimiter = read_csv_rows(input_path)
    orient_col = next((h for h in fieldnames if h.strip().upper() == "ORIENTACOES"), None)
    if orient_col is None:
        orient_col = "ORIENTACOES"
        fieldnames.append(orient_col)
        for row in rows:
            row[orient_col] = ""

    phone_col = next((h for h in fieldnames if h.strip().upper() == "NUM_TELEFONE"), None)
    hora_col = next((h for h in fieldnames if h.strip().upper() == "HORA"), None)
    changed = 0
    for row in rows:
        original = row.get(orient_col, "") or ""
        cleaned = clean_orientacoes(original, single_line=True)
        if cleaned != original:
            changed += 1
        row[orient_col] = cleaned
        if phone_col is not None:
            raw_phone = row.get(phone_col, "") or ""
            digits = re.sub(r"\D", "", raw_phone)
            if len(digits) == 12 and digits.startswith("55") and digits[4] not in "2345":
                row[phone_col] = f"{digits[:4]}9{digits[4:]}"
        if hora_col is not None:
            new_hora, _ = transform_hora(row.get(hora_col, ""))
            row[hora_col] = str(new_hora) if new_hora is not None else ""

    out_csv = (
        output_csv
        if output_csv is not None
        else input_path.with_name(f"{input_path.stem}_limpo.csv")
    )
    write_csv_rows(out_csv, fieldnames, rows, delimiter=",")
    print(
        f"CSV limpo gerado: {out_csv} "
        f"(origem={encoding}, sep='{delimiter}', linhas={len(rows)}, alteradas={changed})"
    )

    if not no_excel:
        scripts_dir = str(Path(__file__).resolve().parent)
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import highlight_excel_serpro as hes

        resolved_flow = flow or infer_flow_from_headers(fieldnames)
        out_excel = (
            excel_path
            if excel_path is not None
            else input_path.with_name(f"{input_path.stem}_highlighted.xlsx")
        )
        stats = hes.export_rows_to_highlighted_excel(
            fieldnames=fieldnames,
            rows=rows,
            sheet_key=resolved_flow,
            output_path=out_excel,
        )
        print(
            f"[{resolved_flow}] total={stats['total']} | ok={stats['ok']} | "
            f"tel_invalido={stats['invalid_phone']} | tel_duplicado={stats['duplicate_phone']} | "
            f"orientacoes_meta={stats['meta_issue']}"
        )
        print(f"Excel destacado gerado: {out_excel}")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Limpa ORIENTACOES em CSV(s) extraído(s) do AGHU e gera Excel destacado para o SERPRO."
    )
    parser.add_argument(
        "input_path",
        type=Path,
        help="Caminho do arquivo CSV ou pasta contendo arquivos CSV",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Caminho do CSV limpo de saída (apenas quando entrada é arquivo; padrão: <nome>_limpo.csv)",
    )
    parser.add_argument(
        "--excel",
        type=Path,
        default=None,
        help="Caminho do .xlsx destacado (apenas quando entrada é arquivo; padrão: <nome>_highlighted.xlsx)",
    )
    parser.add_argument(
        "--no-excel",
        action="store_true",
        help="Gera apenas o CSV limpo, sem gerar o Excel destacado.",
    )
    parser.add_argument(
        "--flow",
        choices=("exames", "consultas", "cirurgias"),
        default=None,
        help="Tipo de fluxo para validação do corpo do template (padrão: detectado pelo cabeçalho).",
    )
    args = parser.parse_args(argv)

    target: Path = args.input_path
    if target.is_dir():
        csv_files = sorted(
            p for p in target.iterdir()
            if p.is_file() and p.suffix.lower() == ".csv" and not p.stem.endswith("_limpo")
        )
        if not csv_files:
            print(f"Erro: nenhum arquivo .csv encontrado em {target}", file=sys.stderr)
            return 1
        rc = 0
        for csv_file in csv_files:
            print(f"\n--- Processando: {csv_file.name} ---")
            if process_file(csv_file, no_excel=args.no_excel, flow=args.flow) != 0:
                rc = 1
        return rc

    if not target.is_file():
        print(f"Erro: arquivo ou pasta não encontrado: {target}", file=sys.stderr)
        return 1

    return process_file(
        target,
        output_csv=args.output,
        excel_path=args.excel,
        no_excel=args.no_excel,
        flow=args.flow,
    )


if __name__ == "__main__":
    raise SystemExit(main())
