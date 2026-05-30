"""Behavioral tests for bionic.py — exercises the real script (no mocks).

Covers:
- bold_word edge cases (length, stopwords, acronyms, accents, ñ)
- transform_prose skip rules (URLs, paths, hex, env vars, IDs, numbers, inline code)
- idempotence (transform(transform(x)) == transform(x))
- HTML mode emits <b>...</b>
- Code fence preservation
- CLI smoke (--help, stdin, file)
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import bionic

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "bionic.py"


# ─── bold_word: length, stopwords, acronyms ─────────────────────────────────


def test_bold_word_short_word_returns_unchanged():
    # "la" has only 2 letters → below the >=3 threshold.
    assert bionic.bold_word("la", False) == "la"


def test_bold_word_four_letter_bolds_half():
    # k = ceil(4/2) = 2 → prefix "ho"
    assert bionic.bold_word("hola", False) == "**ho**la"


def test_bold_word_seven_letter_bolds_ceil_half():
    # k = ceil(7/2) = 4 → prefix "pala"
    assert bionic.bold_word("palabra", False) == "**pala**bra"


def test_bold_word_short_acronym_not_bolded():
    # All-uppercase, length <= 4 → acronym, skipped.
    assert bionic.bold_word("API", False) == "API"
    assert bionic.bold_word("RFC", False) == "RFC"


def test_bold_word_stopword_not_bolded():
    # "los" is a Spanish stopword in the curated list.
    assert bionic.bold_word("los", False) == "los"
    assert bionic.bold_word("the", False) == "the"


def test_bold_word_accented_letters_count():
    # "árboles" has 7 letters (acentos count) → k = 4 → "árbo"
    assert bionic.bold_word("árboles", False) == "**árbo**les"


def test_bold_word_n_tilde_counts():
    # "montaña" has 7 letters → k = 4 → "mont"
    assert bionic.bold_word("montaña", False) == "**mont**aña"


# ─── transform_prose: skip rules ─────────────────────────────────────────────


def test_transform_prose_skips_url():
    out = bionic.transform_prose("ver https://example.com", False)
    assert "https://example.com" in out
    # URL untouched, only "ver" might be bolded (but it has only 3 letters
    # — not a stopword, not an acronym → should be bolded)
    assert "https://example.com" in out


def test_transform_prose_skips_path():
    out = bionic.transform_prose("archivo en ~/.claude/skills/foo.md aqui", False)
    assert "~/.claude/skills/foo.md" in out


def test_transform_prose_skips_hex():
    out = bionic.transform_prose("color #008859 verde", False)
    assert "#008859" in out


def test_transform_prose_skips_env_var():
    out = bionic.transform_prose("uso API_BASE_URL aqui", False)
    assert "API_BASE_URL" in out


def test_transform_prose_skips_id_ticket():
    out = bionic.transform_prose("ticket PROJ-1234 viene", False)
    assert "PROJ-1234" in out


def test_transform_prose_skips_date_number():
    out = bionic.transform_prose("fecha 2026-05-20 aqui", False)
    assert "2026-05-20" in out


def test_transform_prose_skips_inline_code():
    out = bionic.transform_prose("texto `codigo` aqui", False)
    assert "`codigo`" in out


def test_transform_bolds_sentence_final_word():
    # Word ending with sentence-terminating period (followed by whitespace)
    # must still be bolded — only internal dots in tokens like v1.2.3 should bail.
    out = bionic.transform_prose("hola mundo. siguiente oración.", use_html=False)
    assert "**mun**do" in out, f"sentence-final word not bolded: {out!r}"
    assert "**sigui**ente" in out, f"word after sentence-terminator not bolded: {out!r}"


def test_transform_preserves_internal_dot_token():
    # v1.2.3 has internal dots between alphanumeric chars → must NOT be bolded.
    # Surrounding prose words must still get bolded.
    out = bionic.transform_prose("versión v1.2.3 estable", use_html=False)
    assert "v1.2.3" in out, f"internal-dot token corrupted: {out!r}"
    assert "**vers**ión" in out, f"word before token not bolded: {out!r}"
    assert "**esta**ble" in out, f"word after token not bolded: {out!r}"


# ─── idempotence ─────────────────────────────────────────────────────────────


def test_already_bold_not_reprocessed():
    # "**ya**" is already bold — must be respected verbatim (the next word
    # may still be processed).
    out = bionic.transform_prose("**ya** boldeado", False)
    assert "**ya**" in out
    # Should not produce "**ya****" or similar corruption.
    assert "****" not in out


def test_transform_idempotent():
    src = "La lectura bionica reduce las regresiones oculares en pantalla."
    once = bionic.transform_text(src, False)
    twice = bionic.transform_text(once, False)
    assert once == twice


# ─── code fence preservation ────────────────────────────────────────────────


def test_code_fence_block_preserved():
    src = (
        "texto antes del codigo\n"
        "```\n"
        "def foo():\n"
        "    return 42\n"
        "```\n"
        "texto despues\n"
    )
    out = bionic.transform_text(src, False)
    # Body of fence intact:
    assert "def foo():" in out
    assert "    return 42" in out
    # Outside-fence prose was transformed (some word should be bolded):
    assert "**" in out


# ─── HTML mode ──────────────────────────────────────────────────────────────


def test_html_mode_emits_b_tags():
    out = bionic.transform_prose("hola mundo", True)
    assert "<b>" in out
    assert "</b>" in out
    # And NO markdown stars in HTML mode:
    assert "**" not in out


# ─── CLI smoke ──────────────────────────────────────────────────────────────


def test_cli_help_exits_zero():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--help"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0
    assert "usage:" in result.stdout.lower()


def test_cli_stdin_mode():
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        input="el cerebro completa la palabra desde el ancla\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0
    # At least one bold marker should appear in the output.
    assert "**" in result.stdout


def test_cli_file_mode(tmp_md):
    path = tmp_md("lectura bionica facilita la lectura inclusiva.\n")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(path)],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0
    assert "**" in result.stdout
    # Original file must NOT be modified without --write:
    assert path.read_text(encoding="utf-8") == "lectura bionica facilita la lectura inclusiva.\n"


def test_cli_missing_file_exits_nonzero():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "/tmp/does-not-exist-12345.md"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode != 0
    assert "ERROR" in result.stderr or "no existe" in result.stderr
