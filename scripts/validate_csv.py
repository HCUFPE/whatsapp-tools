#!/usr/bin/env python3
"""Validate and optionally fix WhatsApp campaign CSV files for Rede HU Brasil.

Based on the Rede HU Brasil training materials and template catalog:
- Identifies which campaign flow (F01-F04) or individual template (T01-T10)
  the CSV targets based on its header.
- Checks all data-organization, formatting, privacy (LGPD), and Meta policy
  warnings from the training sessions.
- Runs in read-only mode by default. With --fix, applies safe automated fixes
  in-place to the input CSV (UTF-8, quoted text fields).
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import shutil
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from clean_orientacoes import parse_hora_hm, transform_hora

# ---------------------------------------------------------------------------
# Template & Flow definitions from the HU Brasil Catalog
# ---------------------------------------------------------------------------

FLOW_HEADERS: dict[str, dict[str, object]] = {
    "F01": {
        "name": "Consentimento e Confirmação de Consulta",
        "templates": ["T01", "T02", "T06", "T08"],
        "headers": [
            "num_telefone",
            "HOSPITAL_NOME",
            "PACIENTE_NOME",
            "CONSULTA_ESPECIALIDADE",
            "DATA",
            "HORA",
            "ENDERECO",
            "LOCAL",
            "ORIENTACOES",
            "TELEFONE_CONTATO",
        ],
        "optional": {"ORIENTACOES"},
        "body_template": (
            "Sua consulta de {CONSULTA_ESPECIALIDADE} no(a) {HOSPITAL_NOME} está agendado para:\n\n"
            "Data: {DATA}\n"
            "Hora: {HORA}\n"
            "Endereço: {ENDERECO}\n"
            "Local: {LOCAL}\n\n"
            "{ORIENTACOES}\n\n"
            "Você confirma?"
        ),
    },
    "F02": {
        "name": "Consentimento e Confirmação de Exame",
        "templates": ["T01", "T03", "T06", "T08"],
        "headers": [
            "num_telefone",
            "HOSPITAL_NOME",
            "PACIENTE_NOME",
            "EXAME_NOME",
            "DATA",
            "HORA",
            "ENDERECO",
            "LOCAL",
            "ORIENTACOES",
            "TELEFONE_CONTATO",
        ],
        "optional": {"ORIENTACOES"},
        "body_template": (
            "Seu exame {EXAME_NOME} no(a) {HOSPITAL_NOME} está agendado para:\n\n"
            "Data: {DATA}\n"
            "Hora: {HORA}\n"
            "Endereço: {ENDERECO}\n"
            "Local: {LOCAL}\n\n"
            "{ORIENTACOES}\n\n"
            "Você confirma?"
        ),
    },
    "F03": {
        "name": "Consentimento e Confirmação de Cirurgia",
        "templates": ["T01", "T04", "T06", "T08"],
        "headers": [
            "num_telefone",
            "HOSPITAL_NOME",
            "PACIENTE_NOME",
            "DATA",
            "HORA",
            "ENDERECO",
            "LOCAL",
            "ORIENTACOES",
            "TELEFONE_CONTATO",
            "CIRURGIA_NOME",
        ],
        "optional": {"ORIENTACOES"},
        "body_template": (
            "Sua cirurgia {CIRURGIA_NOME} no(a) {HOSPITAL_NOME} está agendada para:\n\n"
            "Data: {DATA}\n"
            "Hora: {HORA}\n"
            "Endereço: {ENDERECO}\n"
            "Local: {LOCAL}\n\n"
            "{ORIENTACOES}\n\n"
            "Você confirma?"
        ),
    },
    "F04": {
        "name": "Consentimento e Confirmação de Disponibilidade Cirúrgica",
        "templates": ["T01", "T05", "T07", "T08"],
        "headers": [
            "num_telefone",
            "HOSPITAL_NOME",
            "PACIENTE_NOME",
            "DATA",
            "TELEFONE_CONTATO",
        ],
        "optional": set(),
        "body_template": (
            "O {HOSPITAL_NOME} está organizando a programação cirúrgica. "
            "Você teria disponibilidade para {DATA}, caso seja chamado(a)?\n\n"
            "Esta mensagem não confirma agendamento, nem data definitiva."
        ),
    },
}

# Words/acronyms that are legitimately uppercase in Brazilian hospital/address text
ALLOWED_UPPER_WORDS = {
    "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS",
    "MT", "PA", "PB", "PE", "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC",
    "SE", "SP", "TO", "BR", "SUS", "HUF", "HU", "HC", "UFPE", "UFMA", "UFRN",
    "UnB", "HUB", "EBSERH", "UTI", "CTI", "UPA", "UBS", "ECG", "EEG", "USG",
    "TC", "RM", "PET", "LEC", "AGHU", "SISREG", "SGAN", "SGAS", "SCS", "SCN",
    "SHIS", "SQN", "SQS", "QI", "QL", "KM", "CEP", "AV", "DR", "DRA",
    "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
}

LOWERCASE_PREPOSITIONS = {
    "da", "de", "do", "das", "dos", "e", "em", "na", "no", "nas", "nos",
    "a", "o", "as", "os", "para", "por", "com", "sem", "ao", "aos", "à", "às",
}

MARKETING_TRIGGER_WORDS = [
    "participe",
    "aproveite",
    "não perca",
    "nao perca",
    "novidades incríveis",
    "novidades incriveis",
    "promoção",
    "promocao",
    "grátis",
    "gratis",
    "imperdível",
    "imperdivel",
    "desconto",
    "oferta",
]

THREAT_PHRASES = [
    "será cancelada",
    "sera cancelada",
    "será cancelado",
    "sera cancelado",
    "perderá a vaga",
    "perdera a vaga",
    "será excluído",
    "sera excluido",
]

PRIVACY_CLINICAL_TERMS = [
    "diagnóstico",
    "diagnostico",
    "laudo",
    "cid ",
    "cid-",
    "cid:",
    "biopsia",
    "biópsia",
    "maligno",
    "metástase",
    "metastase",
    "câncer",
    "cancer",
    "hiv",
]

ALERT_EMOJIS = ["⚠️", "🚨", "❗", "‼️", "📢", "🔥"]

CPF_PATTERN = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
URL_PATTERN = re.compile(r"(https?://|www\.)", re.IGNORECASE)
DATE_DDMMYYYY = re.compile(r"^\d{2}/\d{2}/\d{4}$")
DATE_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
DATE_DASH_BR = re.compile(r"^(\d{2})-(\d{2})-(\d{4})$")
TIME_HHMM = re.compile(r"^\d{2}:\d{2}$")
TIME_HHMMSS = re.compile(r"^(\d{2}:\d{2}):\d{2}$")
TIME_H_FORMAT = re.compile(r"^(\d{1,2})[hH](\d{2})?$")

MAX_BODY_CHARS = 1024
DEFAULT_ORIENTACOES = "Sem orientações adicionais"
EMPTY_ORIENTACOES_VALUES = {"", "-", "-.", "'-", "'-."}

# Common AGHU/SQL export column aliases -> canonical template column (lowercase keys)
COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "num_telefone": ("telefone", "celular", "whatsapp", "fone"),
    "consulta_especialidade": ("especialidade",),
}


@dataclass
class Issue:
    row: int | None  # None for file/header-level issues
    column: str | None
    severity: str  # "ERROR" | "WARNING"
    message: str
    fixed: bool = False


@dataclass
class ValidationResult:
    file_path: Path
    flow_id: str | None = None
    flow_name: str | None = None
    encoding: str = "utf-8"
    issues: list[Issue] = field(default_factory=list)
    total_rows: int = 0
    fixes_applied: int = 0

    def add(
        self,
        severity: str,
        message: str,
        row: int | None = None,
        column: str | None = None,
        fixed: bool = False,
    ) -> None:
        self.issues.append(
            Issue(
                row=row,
                column=column,
                severity=severity,
                message=message,
                fixed=fixed,
            )
        )


def read_raw_file(path: Path) -> tuple[str, str, bool]:
    """Read CSV bytes and detect encoding and BOM.

    Returns (text, detected_encoding, has_bom).
    """
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig"), "utf-8-sig", True
    try:
        return raw.decode("utf-8"), "utf-8", False
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace"), "cp1252", False


def detect_dialect(text: str) -> csv.Dialect:
    """Detect CSV delimiter (comma or semicolon)."""
    sample = text[:4096]
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;")
    except csv.Error:
        return csv.excel


def match_flow(headers: list[str]) -> tuple[str | None, list[str]]:
    """Identify which flow (F01-F04) matches the CSV headers.

    Returns (flow_id, notes).
    """
    cleaned = [h.strip() for h in headers]

    # Exact match first
    for flow_id, spec in FLOW_HEADERS.items():
        if cleaned == spec["headers"]:
            return flow_id, []

    # Case-insensitive or reordered match
    cleaned_lower = {h.lower(): h for h in cleaned}
    for flow_id, spec in FLOW_HEADERS.items():
        expected = spec["headers"]
        expected_lower = [e.lower() for e in expected]
        if set(cleaned_lower.keys()) == set(expected_lower):
            return flow_id, [
                f"Header columns match {flow_id} by name, but differ in casing, whitespace, or order."
            ]

    return None, []


def has_uppercase_issue(value: str) -> bool:
    """Check if text has full-uppercase words (excluding known acronyms)."""
    if not value or not any(c.isalpha() for c in value):
        return False

    words = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", value)
    upper_words = [
        w for w in words
        if len(w) >= 2 and w.isupper() and w not in ALLOWED_UPPER_WORDS
    ]
    return len(upper_words) > 0


def normalize_casing(value: str) -> str:
    """Normalize ALL CAPS words/strings to Portuguese Title Case while keeping acronyms."""
    if not has_uppercase_issue(value):
        return value

    tokens = re.split(r"(\s+)", value.strip())
    result: list[str] = []
    word_idx = 0
    for token in tokens:
        if not token or token.isspace():
            result.append(token)
            continue

        # Strip punctuation around word for acronym check
        match = re.match(r"^([^A-Za-zÀ-ÖØ-öø-ÿ]*)([A-Za-zÀ-ÖØ-öø-ÿ]+)([^A-Za-zÀ-ÖØ-öø-ÿ]*)$", token)
        if not match:
            result.append(token)
            continue

        prefix, word, suffix = match.groups()
        if word in ALLOWED_UPPER_WORDS:
            normalized = word
        elif word.isupper() and len(word) >= 2:
            lower = word.lower()
            if word_idx > 0 and lower in LOWERCASE_PREPOSITIONS:
                normalized = lower
            else:
                normalized = lower.capitalize()
        else:
            normalized = word

        result.append(f"{prefix}{normalized}{suffix}")
        word_idx += 1

    return "".join(result)


def normalize_phone(raw_phone: str) -> tuple[str, list[str], bool]:
    """Normalize phone number to digits-only with DDI 55.

    Returns (normalized_phone, warnings, was_modified).
    """
    warnings: list[str] = []
    digits = re.sub(r"\D", "", raw_phone)
    modified = digits != raw_phone

    if not digits:
        return "", ["Phone number is empty."], False

    if not digits.startswith("55") and len(digits) in (10, 11):
        digits = "55" + digits
        modified = True

    if not digits.startswith("55"):
        warnings.append(f"Phone '{digits}' does not start with DDI 55.")
    elif len(digits) == 12:
        # 55 + 2 DDD + 8 digits
        subscriber = digits[4:]
        if subscriber[0] in "2345":
            warnings.append(
                f"Phone '{digits}' appears to be a landline (fixo); AGHU extraction should select mobile only."
            )
        else:
            warnings.append(
                f"Phone '{digits}' has 12 digits (missing leading 9 for mobile?)."
            )
    elif len(digits) == 13:
        subscriber = digits[4:]
        if subscriber[0] != "9":
            warnings.append(
                f"Phone '{digits}' has 13 digits but subscriber does not start with 9."
            )
    else:
        warnings.append(
            f"Phone '{digits}' has unexpected length ({len(digits)} digits; expected 13 with DDI 55 + DDD + 9XXXXXXXX)."
        )

    return digits, warnings, modified


def normalize_date(val: str) -> tuple[str, bool, str | None]:
    """Validate and optionally fix date to DD/MM/YYYY."""
    s = val.strip()
    if not s:
        return s, False, "DATA is empty."
    if DATE_DDMMYYYY.match(s):
        return s, s != val, None
    m_iso = DATE_ISO.match(s)
    if m_iso:
        y, m, d = m_iso.groups()
        return f"{d}/{m}/{y}", True, None
    m_dash = DATE_DASH_BR.match(s)
    if m_dash:
        d, m, y = m_dash.groups()
        return f"{d}/{m}/{y}", True, None
    return s, False, f"DATA '{s}' does not match DD/MM/YYYY format."


def normalize_time(val: str) -> tuple[str, bool, str | None, bool]:
    """Validate, normalize, and apply shift transformation to HORA.

    Returns (new_value, was_modified, error_or_none, in_shift_range).
    """
    s = val.strip()
    if not s:
        return s, False, "HORA is empty.", False
    if parse_hora_hm(s) is None:
        return s, False, f"HORA '{s}' does not match HH:MM format.", False
    transformed, in_range = transform_hora(s)
    if in_range:
        out = str(transformed)
        return out, out != val, None, True
    return val, False, None, False


def check_text_policies(value: str) -> list[str]:
    """Check LGPD, marketing triggers, threats, URLs, and exclamation marks."""
    issues: list[str] = []
    lower = value.lower()

    if CPF_PATTERN.search(value):
        issues.append("Contains potential CPF/document number (prohibited in active templates).")

    for term in PRIVACY_CLINICAL_TERMS:
        if term in lower:
            issues.append(f"Contains sensitive clinical term '{term.strip()}' (avoid diagnosis/laudo in message).")
            break

    if URL_PATTERN.search(value):
        issues.append("Contains URL in text variable (prefer links in buttons rather than message body).")

    for word in MARKETING_TRIGGER_WORDS:
        if word in lower:
            issues.append(f"Contains marketing trigger '{word}' (risks 9-10x cost reclassification).")
            break

    for phrase in THREAT_PHRASES:
        if phrase in lower:
            issues.append(f"Contains pressuring/threatening phrase '{phrase}' (violates Meta policy).")
            break

    if value.count("!") >= 2:
        issues.append("Contains multiple exclamation marks (can trigger Meta marketing reclassification).")

    for emoji in ALERT_EMOJIS:
        if emoji in value:
            issues.append(f"Contains alert emoji '{emoji}' (can trigger Meta marketing reclassification).")
            break

    return issues


def _resolve_columns_for_flow(
    raw_headers: list[str],
    expected_headers: list[str],
) -> tuple[dict[str, int], list[str], list[str]]:
    """Map expected column names to indices in raw_headers, using aliases if needed.

    Returns (resolved_index_map, extra_headers, alias_notes).
    """
    raw_index_map: dict[str, int] = {}
    for idx, h in enumerate(raw_headers):
        key = h.strip().lower()
        if key and key not in raw_index_map:
            raw_index_map[key] = idx

    expected_lower_set = {e.lower() for e in expected_headers}
    resolved: dict[str, int] = {}
    alias_notes: list[str] = []

    for col_name in expected_headers:
        col_lower = col_name.lower()
        if col_lower in raw_index_map:
            resolved[col_name] = raw_index_map[col_lower]
            continue

        for alias in COLUMN_ALIASES.get(col_lower, ()):
            if alias in raw_index_map and alias not in expected_lower_set:
                src_idx = raw_index_map[alias]
                resolved[col_name] = src_idx
                alias_notes.append(
                    f"Column '{raw_headers[src_idx].strip()}' mapped to '{col_name}'."
                )
                break

    used_indices = set(resolved.values())
    extra_headers = [h for idx, h in enumerate(raw_headers) if idx not in used_indices]
    return resolved, extra_headers, alias_notes


def validate_and_fix_csv(
    path: Path,
    apply_fix: bool = False,
    flow_id: str | None = None,
) -> ValidationResult:
    """Validate a campaign CSV file and optionally apply safe fixes in-place."""
    result = ValidationResult(file_path=path)

    if flow_id is not None:
        flow_id = flow_id.strip().upper()
        if flow_id not in FLOW_HEADERS:
            result.add("ERROR", f"Unknown flow/template '{flow_id}'. Expected one of: {', '.join(FLOW_HEADERS)}.")
            return result

    if not path.exists():
        result.add("ERROR", f"File not found: {path}")
        return result

    raw_text, encoding, has_bom = read_raw_file(path)
    result.encoding = encoding

    if encoding != "utf-8":
        result.add(
            "WARNING",
            f"File encoding is '{encoding}' (expected CSV UTF-8 without BOM).",
            fixed=apply_fix,
        )

    dialect = detect_dialect(raw_text)
    if getattr(dialect, "delimiter", ",") != ",":
        result.add(
            "WARNING",
            f"CSV uses delimiter '{dialect.delimiter}' instead of standard comma ','.",
            fixed=apply_fix,
        )

    reader = csv.reader(io.StringIO(raw_text), dialect=dialect)
    rows = list(reader)
    if not rows:
        result.add("ERROR", "CSV file is empty.")
        return result

    raw_headers = rows[0]
    data_rows = rows[1:]
    result.total_rows = len(data_rows)

    if flow_id is None:
        detected_flow, header_notes = match_flow(raw_headers)
        result.flow_id = detected_flow
        if not detected_flow:
            result.add(
                "ERROR",
                f"Header does not match any known flow (F01-F04): {raw_headers}",
            )
            return result
        flow_id = detected_flow
        for note in header_notes:
            result.add("WARNING", note, fixed=apply_fix)

    result.flow_id = flow_id
    spec = FLOW_HEADERS[flow_id]
    result.flow_name = str(spec["name"])
    expected_headers: list[str] = list(spec["headers"])  # type: ignore[arg-type]
    optional_cols: set[str] = set(spec["optional"])  # type: ignore[arg-type]
    body_template: str = str(spec["body_template"])

    resolved_col_map, extra_headers, alias_notes = _resolve_columns_for_flow(
        raw_headers, expected_headers
    )
    missing_cols: set[str] = set()

    for note in alias_notes:
        result.add("WARNING", note, fixed=apply_fix)

    if extra_headers:
        result.add(
            "WARNING",
            f"Extra column(s) not in {flow_id} will be removed: {extra_headers}.",
            fixed=apply_fix,
        )

    for col_name in expected_headers:
        if col_name not in resolved_col_map:
            missing_cols.add(col_name)
            if col_name in optional_cols:
                if col_name == "ORIENTACOES":
                    result.add(
                        "WARNING",
                        f"Optional column '{col_name}' missing for {flow_id}; filled with '{DEFAULT_ORIENTACOES}'.",
                        column=col_name,
                        fixed=apply_fix,
                    )
                else:
                    result.add(
                        "WARNING",
                        f"Optional column '{col_name}' missing for {flow_id}; added as empty.",
                        column=col_name,
                        fixed=apply_fix,
                    )
            else:
                result.add(
                    "ERROR",
                    f"Mandatory column '{col_name}' missing for {flow_id}.",
                    column=col_name,
                )

    if (
        not extra_headers
        and not missing_cols
        and not alias_notes
        and [h.strip() for h in raw_headers] != expected_headers
        and not any("differ in casing" in i.message for i in result.issues)
    ):
        result.add(
            "WARNING",
            f"Header columns match {flow_id} by name, but differ in casing, whitespace, or order.",
            fixed=apply_fix,
        )
    elif (extra_headers or missing_cols or alias_notes) and [h.strip() for h in raw_headers] != expected_headers:
        result.add(
            "WARNING",
            f"Header structured to match {flow_id} column order.",
            fixed=apply_fix,
        )

    # Check if text fields in raw file are quoted
    non_empty_lines = [ln for ln in raw_text.splitlines()[1:] if ln.strip()]
    if non_empty_lines and any('"' not in ln for ln in non_empty_lines):
        result.add(
            "WARNING",
            "Not all rows have text fields enclosed in quotes (expected CSV UTF-8 with quoted texts).",
            fixed=apply_fix,
        )

    # Map existing columns (case-insensitive / aliased) to expected order
    normalized_rows: list[list[str]] = []
    phone_counter: Counter[str] = Counter()
    phone_rows: dict[str, list[int]] = {}

    for row_idx, raw_row in enumerate(data_rows, start=2):
        # Pad short rows
        padded = raw_row + [""] * max(0, len(raw_headers) - len(raw_row))
        row_dict: dict[str, str] = {}

        for col_name in expected_headers:
            if col_name in missing_cols:
                row_dict[col_name] = DEFAULT_ORIENTACOES if col_name == "ORIENTACOES" else ""
                continue
            src_idx = resolved_col_map[col_name]
            val = padded[src_idx]
            cleaned_ws = re.sub(r"\s+", " ", val.strip())
            if cleaned_ws != val:
                result.add(
                    "WARNING",
                    "Leading/trailing or repeated whitespace.",
                    row=row_idx,
                    column=col_name,
                    fixed=apply_fix,
                )
                if apply_fix:
                    val = cleaned_ws
                    result.fixes_applied += 1

            if col_name == "num_telefone":
                norm_phone, phone_warns, phone_mod = normalize_phone(val)
                if phone_mod:
                    result.add(
                        "WARNING",
                        f"Phone '{val}' normalized to '{norm_phone}' (DDI 55 + digits only).",
                        row=row_idx,
                        column=col_name,
                        fixed=apply_fix,
                    )
                    if apply_fix:
                        val = norm_phone
                        result.fixes_applied += 1
                for w in phone_warns:
                    result.add("WARNING", w, row=row_idx, column=col_name)

                check_key = norm_phone or val
                if check_key:
                    phone_counter[check_key] += 1
                    phone_rows.setdefault(check_key, []).append(row_idx)

            elif col_name == "DATA":
                norm_d, d_mod, d_err = normalize_date(val)
                if d_err:
                    result.add("ERROR", d_err, row=row_idx, column=col_name)
                elif d_mod:
                    result.add(
                        "WARNING",
                        f"Date '{val}' formatted to '{norm_d}'.",
                        row=row_idx,
                        column=col_name,
                        fixed=apply_fix,
                    )
                    if apply_fix:
                        val = norm_d
                        result.fixes_applied += 1

            elif col_name == "HORA":
                norm_t, t_mod, t_err, t_in_range = normalize_time(val)
                if t_err:
                    result.add("ERROR", t_err, row=row_idx, column=col_name)
                elif not t_in_range:
                    result.add(
                        "WARNING",
                        f"Time '{val}' is outside 07:00-12:59 and 13:00-19:00; kept as is.",
                        row=row_idx,
                        column=col_name,
                    )
                elif t_mod:
                    result.add(
                        "WARNING",
                        f"Time '{val}' formatted to '{norm_t}'.",
                        row=row_idx,
                        column=col_name,
                        fixed=apply_fix,
                    )
                    if apply_fix:
                        val = norm_t
                        result.fixes_applied += 1

            else:
                if col_name == "ORIENTACOES" and val.strip() in EMPTY_ORIENTACOES_VALUES:
                    result.add(
                        "WARNING",
                        f"ORIENTACOES is empty or placeholder ('{val.strip()}'); replaced with '{DEFAULT_ORIENTACOES}'.",
                        row=row_idx,
                        column=col_name,
                        fixed=apply_fix,
                    )
                    if apply_fix:
                        val = DEFAULT_ORIENTACOES
                        result.fixes_applied += 1

                if not val.strip() and col_name not in optional_cols:
                    result.add(
                        "ERROR",
                        f"Mandatory column '{col_name}' is empty.",
                        row=row_idx,
                        column=col_name,
                    )

                if col_name != "TELEFONE_CONTATO" and has_uppercase_issue(val):
                    fixed_case = normalize_casing(val)
                    result.add(
                        "WARNING",
                        f"Text contains ALL CAPS words ('{val}').",
                        row=row_idx,
                        column=col_name,
                        fixed=apply_fix,
                    )
                    if apply_fix:
                        val = fixed_case
                        result.fixes_applied += 1

                for policy_msg in check_text_policies(val):
                    result.add("WARNING", policy_msg, row=row_idx, column=col_name)

                if col_name != "TELEFONE_CONTATO" and val.count("!") >= 2 and apply_fix:
                    val = re.sub(r"!{2,}", "!", val)
                    result.fixes_applied += 1

            row_dict[col_name] = val

        # Check rendered template body length (1024 char limit)
        try:
            rendered = body_template.format(**row_dict)
            if len(rendered) > MAX_BODY_CHARS:
                result.add(
                    "ERROR",
                    f"Rendered template body is {len(rendered)} chars (exceeds {MAX_BODY_CHARS}-char Meta limit).",
                    row=row_idx,
                )
        except KeyError:
            pass

        normalized_rows.append([row_dict[c] for c in expected_headers])

    # Duplicate phone check
    for phone, r_nums in phone_rows.items():
        if len(r_nums) > 1:
            result.add(
                "WARNING",
                f"Duplicate num_telefone '{phone}' in rows {r_nums} (campaign module overwrites variables; split into separate campaigns).",
                column="num_telefone",
            )

    if apply_fix:
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=",", quoting=csv.QUOTE_ALL, lineterminator="\n")
            writer.writerow(expected_headers)
            writer.writerows(normalized_rows)

    return result


def print_report(result: ValidationResult, apply_fix: bool) -> None:
    """Print human-readable validation report."""
    print(f"File: {result.file_path}")
    if result.flow_id:
        print(f"Detected Flow: {result.flow_id} - {result.flow_name}")
    else:
        print("Detected Flow: UNKNOWN")
    print(f"Encoding: {result.encoding} | Data Rows: {result.total_rows}")
    print(f"Mode: {'FIX (in-place)' if apply_fix else 'READ-ONLY'}")
    print("-" * 60)

    if not result.issues:
        print("OK: No warnings or errors found.")
        return

    for issue in result.issues:
        loc_parts = []
        if issue.row is not None:
            loc_parts.append(f"Row {issue.row}")
        if issue.column is not None:
            loc_parts.append(f"Col '{issue.column}'")
        loc = f"[{' | '.join(loc_parts)}] " if loc_parts else ""
        status = " (FIXED)" if issue.fixed else ""
        print(f"[{issue.severity}]{status} {loc}{issue.message}")

    errors = sum(1 for i in result.issues if i.severity == "ERROR" and not i.fixed)
    remaining_warns = sum(1 for i in result.issues if i.severity == "WARNING" and not i.fixed)
    fixed_count = sum(1 for i in result.issues if i.fixed)
    print("-" * 60)
    print(
        f"Summary: {errors} error(s), {remaining_warns} unfixed warning(s), {fixed_count} issue(s) fixed."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate and optionally fix Rede HU Brasil WhatsApp campaign CSVs."
    )
    parser.add_argument("csv_file", type=Path, help="Path to the CSV file to validate.")
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Apply safe automated fixes in-place to the CSV file.",
    )
    parser.add_argument(
        "--pending-dir",
        type=Path,
        default=None,
        help="If set and validation passes with no remaining issues, copy the clean CSV to this pending folder.",
    )
    parser.add_argument(
        "--department",
        type=str,
        default=None,
        help="Optional department subfolder under --pending-dir (e.g., cardiologia).",
    )
    flow_group = parser.add_mutually_exclusive_group()
    flow_group.add_argument(
        "--flow",
        "--template",
        dest="flow",
        type=str.upper,
        choices=list(FLOW_HEADERS.keys()),
        default=None,
        help="Explicitly specify the campaign flow/template (F01-F04) to structure the CSV.",
    )
    for fid, fspec in FLOW_HEADERS.items():
        flow_group.add_argument(
            f"--{fid}",
            f"--{fid.lower()}",
            dest="flow",
            action="store_const",
            const=fid,
            help=f"Shortcut for --flow {fid} ({fspec['name']}).",
        )
    args = parser.parse_args(argv)

    result = validate_and_fix_csv(args.csv_file, apply_fix=args.fix, flow_id=args.flow)
    print_report(result, apply_fix=args.fix)

    has_blocking = any(not i.fixed for i in result.issues)
    if not has_blocking and args.pending_dir is not None:
        dest_dir = args.pending_dir / args.department if args.department else args.pending_dir
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / args.csv_file.name
        shutil.copy2(args.csv_file, dest_path)
        print(f"Promoted clean CSV to pending folder: {dest_path}")

    return 1 if has_blocking else 0


if __name__ == "__main__":
    sys.exit(main())
