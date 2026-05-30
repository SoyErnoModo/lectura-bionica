<p align="center">
  <img src="assets/cover.svg" alt="lectura-bionica — lectura asistida para TDAH y dislexia con bionic reading y WCAG 2.2 AA" width="100%"/>
</p>

<h1 align="center">lectura-bionica</h1>

<p align="center">
  <em>Lectura asistida para TDAH y dislexia. Bionic reading, WCAG 2.2 AA, idempotente.</em>
</p>

<p align="center">
  <a href="https://github.com/SoyErnoModo/lectura-bionica/actions/workflows/ci.yml"><img src="https://github.com/SoyErnoModo/lectura-bionica/actions/workflows/ci.yml/badge.svg" alt="ci"/></a>
  <img src="https://img.shields.io/badge/python-3.11+-008859.svg" alt="python 3.11+"/>
  <img src="https://img.shields.io/badge/license-MIT-008859.svg" alt="MIT"/>
</p>

<p align="center">
  <a href="#instalación">Instalación</a> ·
  <a href="#cómo-se-usa">Cómo se usa</a> ·
  <a href="#el-problema-que-resuelve">Problema</a> ·
  <a href="#cómo-funciona">Cómo funciona</a> ·
  <a href="#créditos">Créditos</a>
</p>

---

## El problema que resuelve

Leés un documento largo. Un PR, un RFC, un mail de 3 pantallas, un brief técnico. Los ojos vuelven dos palabras atrás cada vez que perdés el hilo — eso se llama **regresión ocular**. Pasa más con pantallas chicas, fatiga visual, TDAH o dislexia.

La **lectura biónica** soluciona eso con una técnica simple: poner en **negrita la primera mitad de cada palabra**. El ojo ancla en el prefijo, el cerebro completa la palabra por inferencia, y dejás de releer mecánicamente.

> _Es una **ay**uda **tip**ográfica que **red**uce la **car**ga **vis**ual sin **cam**biar el **sen**tido del **te**xto._

`lectura-bionica` te da un transformador local que aplica esta técnica a Markdown o HTML — respetando todo lo que **no** querés tocar: código, URLs, paths, IDs, números, hex, env vars.

---

## Qué hace, en una línea

Toma un archivo (o stdin), pone en negrita la primera mitad de cada palabra de 3 o más letras y deja todo lo demás intacto. Idempotente.

---

## Cómo se usa

Dentro de Claude Code, escribís:

```
/lectura-bionica
```

Y a partir de ese momento Claude aplica bionic a su prose de salida. También podés correr el script directo sobre un archivo:

```bash
python3 ~/.claude/skills/lectura-bionica/scripts/bionic.py docs/mi-rfc.md > docs/mi-rfc.bionic.md
```

O sobre `stdin`:

```bash
echo "Bionic reading reduce las regresiones oculares." | python3 ~/.claude/skills/lectura-bionica/scripts/bionic.py
# → **Bio**nic **read**ing **red**uce las **regres**iones **ocul**ares.
```

O con HTML para meterlo en un deck o página web:

```bash
python3 ~/.claude/skills/lectura-bionica/scripts/bionic.py --html input.html > output.bionic.html
```

O en modo dry-run para ver el diff antes de tocar nada:

```bash
python3 ~/.claude/skills/lectura-bionica/scripts/bionic.py --check input.md
```

---

## Lo que ves cuando lo corrés

| Input | Output |
|-------|--------|
| `La lectura biónica reduce las regresiones oculares.` | `La `**`lect`**`ura `**`bión`**`ica `**`red`**`uce las `**`regres`**`iones `**`ocul`**`ares.` |
| `Color: #008859 — ticket PROJ-1234` | `Color: #008859 — ticket PROJ-1234` _(intacto)_ |
| `` Ejecutá `pnpm install` y listo. `` | `` Ejecutá `pnpm install` y listo. `` _(inline code intacto)_ |
| Bloque ` ``` ` de código | Pasa entero sin tocar |

Hay un ejemplo completo de ~200 palabras en [`examples/before.md`](examples/before.md) y su transformación en [`examples/after.md`](examples/after.md).

---

## Instalación

Necesitás:
- **Python 3.11+** (instalalo con `brew install python@3.13` en macOS, o vía package manager en Linux).
- **Claude Code** instalado si querés el slash command ([guía oficial](https://docs.anthropic.com/en/docs/claude-code)). Sin Claude Code el script anda igual como CLI.

### Opción A · una línea

```bash
curl -fsSL https://raw.githubusercontent.com/SoyErnoModo/lectura-bionica/main/install.sh | bash
```

### Opción B · manual

```bash
git clone https://github.com/SoyErnoModo/lectura-bionica.git
cd lectura-bionica
./install.sh
```

El instalador copia:
- El **skill** a `~/.claude/skills/lectura-bionica/` (para que `/lectura-bionica` ande dentro de Claude Code).
- El **agente** a `~/.claude/agents/lectura-bionica.md` (para deep-dive: comparación before/after, integración con docs largos, tipografía variable).

Eso es todo. Abrís Claude Code y ya podés escribir `/lectura-bionica`, o corrés el script directo desde la terminal.

---

## Cómo funciona

El algoritmo es simple:

```
para cada palabra W del texto:
    si W está dentro de código / URL / path / id / hex / env var:
        emitir W tal cual
        continuar

    letras = contar letras alfabéticas en W (incluye acentos y ñ)
    si letras < 3:
        emitir W tal cual
        continuar

    k = ceil(letras / 2)
    emitir "**" + W[:k] + "**" + W[k:]
```

Lo difícil no es la regla — es **qué NO tocar**. El script:

- Salta bloques de código (` ``` `) e inline code (`` ` ``).
- Salta URLs (`https://…`, `www.…`), paths (`~/.claude/`, `./foo`, `/var/log`), env vars (`API_BASE_URL`, `API_TOKEN`), hex (`#008859`), IDs Jira (`PROJ-1234`), números (`123`, `$4.500`, `2026-05-20`).
- Salta stopwords cortas (`los`, `las`, `the`, `and`, `but`, …) y acrónimos all-uppercase de ≤4 chars (`RFC`, `SEO`, `URL`, `API`, `JSON`) — bolderlos queda ruidoso.
- Respeta lo que **ya** está en negrita: pasarlo dos veces produce el mismo output (idempotente).

Soporta Markdown (`**bold**`, default) y HTML (`<b>bold</b>` con `--html`). Sin dependencias externas — todo Python stdlib.

---

## Casos típicos de uso

> _"Me cuesta leer este RFC de 12 páginas, los ojos vuelven dos palabras atrás."_
> `python3 bionic.py rfc.md --check` → diff. Si te gusta, `--write`. Reducís fatiga sin cambiar el contenido.

> _"Quiero que Claude me responda en bionic para procesarlo más rápido."_
> `/lectura-bionica` dentro de Claude Code activa el modo para la sesión.

> _"Tengo un deck HTML con bloques largos de prose técnica."_
> `python3 bionic.py --html deck.html > deck.bionic.html` y servís la versión accesible.

> _"Quiero comparar el antes y el después en un solo pantallazo."_
> Invocás el agent companion: te arma un side-by-side con métricas (palabras boldeadas, palabras saltadas por categoría) para evaluar si vale la pena por documento.

---

## Privacidad

Todo corre **localmente en tu máquina**. El script lee un archivo (o stdin), transforma el texto, y escribe en stdout (o, con `--write`, sobrescribe el archivo).

- No sube nada a un servidor.
- No depende de un API externo.
- No deja telemetría ni logs.
- Stdlib pura — auditable de punta a punta en `scripts/bionic.py` (~200 líneas).

---

## Roadmap

- **Fase 2**: integrar OpenDyslexic / Atkinson Hyperlegible como fuentes opt-in en hosts HTML.
- **Fase 3**: extender exclusiones a CamelCase técnico (`BankOrCreditUnion`, `SearchAction`) para que tampoco se bold.
- **Fase 4**: plugin para Obsidian / VS Code que aplique bionic en vivo a la vista de lectura, sin tocar el source.
- **Fase 5**: configuración por archivo (`.bionicrc`) para custom stopwords y siglas por proyecto.

---

## Créditos

- Concepto: [**Bionic Reading**](https://en.wikipedia.org/wiki/Bionic_Reading) — técnica tipográfica que ancla la atención visual en el prefijo de cada palabra.
- Estándares: [**WCAG 2.2 AA**](https://www.w3.org/WAI/WCAG22/Understanding/) — específicamente [SC 1.4.8 Visual Presentation](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html) y [SC 1.4.12 Text Spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html).
- Construido para [Claude Code](https://docs.anthropic.com/en/docs/claude-code) de Anthropic — pero el script CLI anda solo, sin Claude.
- Inspirado por la idea de que la accesibilidad lectora no es un nicho — es para cualquiera que lea pantallas largas.

Autor: **Hernán De Souza** — Sr AI Engineer. Si lo mejorás, abrime un PR.

---

## Licencia

[MIT](LICENSE). Hacé lo que quieras con esto — copiá, modificá, distribuilo. Sólo no me eches la culpa si rompés algo.
