---
name: lectura-bionica
description: Bionic-reading transformer for assisted reading (ADHD/dyslexia/eye-strain). Bolds the first ceil(N/2) letters of each word with N>=3 alphabetic letters so the brain anchors on the prefix and completes the rest by inference. Idempotent; respects code fences, inline code, URLs, paths, env vars, hex, IDs, numbers and already-bolded text. Markdown by default, HTML via `--html`. Auto-invoke when the user says (ES/EN) "lectura biónica", "bionic reading", "modo TDAH", "ADHD mode", "bold half", "pasalo a bionic", "transformá esto a bionic", "/lectura-bionica", or when they ask to adapt long prose for reading accessibility. Foundation — WCAG 2.2 AA (SC 1.4.8 Visual Presentation + SC 1.4.12 Text Spacing) + the Bionic Reading concept.
---

# lectura-bionica

Skill for assisted reading — your eyes anchor on the bolded prefix, your brain completes the word. Cuts ocular regressions, visual fatigue and cognitive load in long blocks of prose. Designed for ADHD, dyslexia, small screens, and dense technical reading.

References:
- WCAG 2.2 AA · [SC 1.4.8 Visual Presentation](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html) and [SC 1.4.12 Text Spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html).
- [Bionic Reading concept](https://en.wikipedia.org/wiki/Bionic_Reading) — typographic technique that highlights the leading letters of each word to guide the eye.

## When to invoke

- Manual: `/lectura-bionica`, "pasalo a lectura biónica", "modo TDAH", "ADHD mode", "bionic mode", "bold half".
- Implicit: the user asks to adapt a long text (>150 words), asks for reading accessibility, says they have trouble reading dense prose, or references bionic reading.
- In a session: when the user toggles the skill on for the rest of the conversation.

## Hard rules

1. **Anchor = first half** of each word with `>= 3 letters`. Use `Math.ceil(N/2)` letters wrapped in `**bold**` (markdown) or `<b>` (HTML).
2. **Words < 3 letters** stay raw (en, es, de, la, el, mi, tu, su, un, ya, no, etc.).
3. **Coverage**: prose only. **Never** apply to:
   - Code blocks (` ``` `) nor inline code (`` ` ``).
   - Numbers, amounts, dates, IDs (`123`, `$4.500`, `2026-05-20`, `PROJ-1234`).
   - URLs, paths, env vars, hex/rgb, tokens (`#008859`, `API_BASE_URL`, `~/.claude/`).
   - Inputs, forms, placeholders, transactional values, mandates.
   - UI identifiers (CSS selectors, component names, `data-*` attrs).
4. **Single source of truth** per word: if a word contains a digit or non-letter symbol adjacent to the prefix, **do not bold**.
5. **Do not re-process** already-bolded text: if a word already has `**` or `<b>`, respect it.
6. **Language-agnostic**: works on ES, EN, and mixed prose. Accents and ñ count as letters.

## Extended typography + accessibility (opt-in)

These apply when the host (HTML/deck/web) supports CSS custom properties:

| Control            | Values                | Default | WCAG                |
| ------------------ | ---------------------- | ------- | ------------------- |
| Font size          | 100% · 115% · 130%     | 100%    | SC 1.4.4            |
| Line height        | 1.5× · 1.7× · 1.9×     | 1.5×    | SC 1.4.12           |
| Letter tracking    | 0 · +2% · +4%          | 0       | SC 1.4.12           |
| Word spacing       | 0 · +8% · +12%         | 0       | SC 1.4.12           |

No extra JS. Default leaves everything untouched until the user opts in.

**Target**: WCAG 2.2 AA (SC 1.4.8 Visual Presentation, SC 1.4.12 Text Spacing). AAA is out of scope for the MVP. Dyslexic-friendly fonts (e.g. OpenDyslexic) live in phase 2.

## Algorithm (reference)

```
for each word W in the text:
    if W is part of code / number / URL / id / hex / env var:
        emit W as-is
        continue

    alpha_letters = count of letters in W (incl. accents and ñ)
    if alpha_letters < 3:
        emit W as-is
        continue

    k = ceil(alpha_letters / 2)
    prefix = first k letters of W
    suffix = the rest
    emit "**" + prefix + "**" + suffix
```

Reference implementation in [scripts/bionic.py](scripts/bionic.py). Markdown by default (`**bold**`); flag `--html` emits `<b>`.

## Usage

### Transform inline (Claude)

When the skill is active in a session, **Claude applies bionic to its own prose output** (not to code blocks, not to data tables, not to IDs). Example:

> **Bio**nic **read**ing **wra**ps the **fir**st **ha**lf of **ea**ch **lon**ger **wo**rd in **bo**ld to **cre**ate a **vis**ual **anc**hor.

### Transform a file / long text

```bash
# Markdown (default)
python3 ~/.claude/skills/lectura-bionica/scripts/bionic.py docs/long-doc.md > docs/long-doc.bionic.md

# Inline HTML (for slides/web)
python3 ~/.claude/skills/lectura-bionica/scripts/bionic.py --html input.html > output.bionic.html

# From stdin
echo "Hello world this is a bionic reading test" | python3 ~/.claude/skills/lectura-bionica/scripts/bionic.py

# Dry-run (shows the diff without writing)
python3 ~/.claude/skills/lectura-bionica/scripts/bionic.py --check input.md
```

### Session toggle

- "activate bionic" / "ADHD mode on" → apply to all subsequent replies.
- "exit bionic" / "ADHD mode off" → back to plain prose.

## What it does NOT do (explicit scope)

- Does not rewrite inputs, forms, amounts, IDs or transactional data.
- Does not change the system font nor install OpenDyslexic (phase 2).
- Does not translate, does not spellcheck, does not summarize — it only assists reading.
- Does not process the same text twice (idempotent).

## Examples

See [examples/before.md](examples/before.md) and [examples/after.md](examples/after.md) for a real before/after on ~200 words of mixed ES/EN prose including a URL, inline code, a hex color and a number — all of which are preserved.

## Implementation notes (pitfalls already wrestled with)

If you (or I) refactor `bionic.py`, avoid these traps that break idempotence and/or corrupt output:

1. **Protection placeholders must NOT contain letters nor `[A-Z][A-Z0-9_]{2,}`**. The first version used `\0PROT{i}\0` and `RE_ENV_VAR` re-captured `PROT0` as an env var, losing the original URL. Use Unicode Private Use Area characters: `<idx>`. PUA does not match any `\w`, `[A-Z]`, or common symbol class.

2. **`RE_PATH` must require a `/` prefix**. A naive `[~./]` matches `.txt` and hides the dot that `repl_word` uses as context to skip bolding `llms`. Correct pattern: `(?:~/|\./|\.\./|/)[\w./\-]+`.

3. **In Python, `"" in "/_-."` evaluates True** (empty substring). In `repl_word`, check truthy first: `if (prev and prev in "/_-.") or (nxt and nxt in "/_-."):`. Without this guard, words at the start/end of the text never get bolded.

4. **Order of `protect()` matters**:
   - `RE_INLINE_CODE` → first (opaque blocks).
   - `RE_ALREADY_BOLD` → BEFORE `RE_HTML_TAG` so it captures the entire `<b>...</b>` (with trailing letters) and keeps idempotence under `--html`.
   - `RE_HTML_TAG` → BEFORE `RE_PATH`. Otherwise `/p` inside `</p>` matches as a path and corrupts the tag → broken `<...>` output.

5. **Idempotence**: `RE_ALREADY_BOLD` extends the match to suffix letters (`\*\*…\*\*[a-záéíóú…]*` and `<b>…</b>[a-záéíóú…]*`). Without that extension, a second pass re-processes the tail (`**bold**eado` → `**bold****ea**do`).

6. **Short all-uppercase acronyms (<=4 chars) are not bolded** (RFC, SEO, URL, API, JSON). Bolding them looks noisy. Short stopwords are also excluded.

## Layout

```
~/.claude/skills/lectura-bionica/
├── SKILL.md          # This file
├── README.md         # Quick start
└── scripts/
    └── bionic.py     # Transformer: stdin/file → markdown/HTML
```

## Origin

Built as a portable, idempotent implementation of the bionic-reading idea on top of the WCAG 2.2 AA text-spacing rules. The script is self-contained Python stdlib — no dependencies, runs anywhere Python 3.11+ is available.
