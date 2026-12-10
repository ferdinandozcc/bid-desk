"""Optional: a model reads a real tender text and proposes the requirements; code decides what is accepted.

  ANTHROPIC_API_KEY=... python -m bid.agent segments/formacion/pliegos/FOR-2027-014.md

The model only proposes. Every proposal goes through the same `check()` as the rule-based extractor, so a
requirement without a literal quote on its page, or with a number that is not in its quote, is rejected and
reported, never silently kept.
"""
from __future__ import annotations

import json
import os
import sys

from .pliego import Pliego, check, extract

PROMPT = """Eres el agente que lee pliegos para una mesa de licitaciones.
Devuelve SOLO un JSON: una lista de requisitos de solvencia o de admisión, cada uno con
"id", "tipo" (volumen_negocio, contratos_similares, certificado, acreditacion, clasificacion, personal u otro),
"cita" (la frase EXACTA del pliego, copiada sin cambiar nada), "pagina" (el número de la marca <!-- página N -->)
y "params", un objeto JSON con solo números o nombres que aparezcan en la cita. Usa estas claves:
volumen_negocio {{"minimo": número}}; contratos_similares {{"numero", "anios", "importe_minimo"}};
certificado {{"nombre": "ISO 9001" o "Esquema Nacional de Seguridad, categoría media"}};
acreditacion {{"registro": texto}}; clasificacion {{"codigo": "U1"}}; personal {{"rol", "anios"}}.
Los importes van como número sin puntos de miles (225000).
Si no puedes citar una frase exacta, no incluyas el requisito.

PLIEGO:
{texto}"""


def propose(p: Pliego, model: str | None = None) -> list[dict]:
    import anthropic  # optional dependency: pip install -e ".[llm]"
    text = "\n".join(f"<!-- página {n} -->\n{t}" for n, t in sorted(p.paginas.items()) if n)
    msg = anthropic.Anthropic().messages.create(
        model=model or os.getenv("BID_MODEL", "claude-haiku-5-5"), max_tokens=2000,
        messages=[{"role": "user", "content": PROMPT.format(texto=text)}])
    raw = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    start, end = raw.find("["), raw.rfind("]")
    return json.loads(raw[start:end + 1]) if start >= 0 else []


def main(path: str) -> int:
    p = extract(path)
    reqs = propose(p)
    result = check(p, reqs)
    print(json.dumps({"propuestos": len(reqs), **result}, ensure_ascii=False, indent=1))
    return 0 if result["aprobado"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
