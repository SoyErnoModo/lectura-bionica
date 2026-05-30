# Before — original prose

La lectura biónica es una técnica tipográfica que envuelve la primera mitad de cada palabra en negrita para crear un ancla visual. El ojo no recorre la palabra completa: ancla en el prefijo y el cerebro completa el resto por inferencia. Funciona porque el sistema visual ya hace algo parecido cuando leemos rápido — el bionic-reading sólo lo amplifica.

The technique helps readers with ADHD, dyslexia, or just plain screen fatigue. It is not a replacement for clear writing — if a sentence is bad, bolding the first half of every word will not save it. But for dense technical prose, RFC drafts, or 12-page briefs, it cuts the number of ocular regressions per paragraph.

La implementación de referencia vive en `scripts/bionic.py` (~200 líneas, sin dependencias externas). Soporta Markdown y HTML, respeta bloques de código como ```` ```python ````, URLs como https://example.com, paths como `~/.claude/skills/`, env vars como API_BASE_URL, hex como #008859 y IDs como PROJ-1234. Pasarlo dos veces no rompe el output — es idempotente.

El estándar de referencia es WCAG 2.2 AA: SC 1.4.8 (Visual Presentation) y SC 1.4.12 (Text Spacing). Aplica desde 2026-05-20 a cualquier doc largo donde la prose pese más que los datos.
