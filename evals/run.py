"""Evals for the agent that reads tenders.

  python -m evals.run           # the citation gate on recorded proposals in evals/casos.json, one of them adversarial
  python -m evals.run --live    # the model reads every tender in segments/ now (needs ANTHROPIC_API_KEY)

Live, two things are measured on each tender. Precision: at least 90% of what the model proposes passes the citation
gate (what fails is rejected, never kept). Recall: every requirement the rule-based extractor finds is among what the
model proposed and the gate accepted.
"""
import json
import sys
from pathlib import Path

from bid.pliego import check, extract

ROOT = Path(__file__).resolve().parent.parent


def same(tipo: str, params: dict, prop: dict) -> bool:
    """A proposal finds a requirement when the type matches, numbers are equal and names agree, ignoring case."""
    got = prop.get("params") or {}
    if prop.get("tipo") != tipo:
        return False
    for k, v in params.items():
        g = got.get(k)
        if isinstance(v, int | float):
            if not isinstance(g, int | float) or float(g) != float(v):
                return False
        elif not isinstance(g, str) or (v.lower() not in g.lower() and g.lower() not in v.lower()):
            return False
    return True


def live() -> int:
    from bid.agent import propose
    ok = True
    for f in sorted((ROOT / "segments").glob("*/pliegos/*.md")):
        p = extract(f)
        props = propose(p)
        r = check(p, props)
        rejected = {x["id"] for x in r["rechazados"]}
        accepted = [x for x in props if isinstance(x, dict) and x.get("id") not in rejected]
        precision = len(accepted) / len(props) if props else 0
        missed = [q.id for q in p.requisitos if not any(same(q.tipo, q.params, x) for x in accepted)]
        passed = precision >= 0.9 and not missed
        ok &= passed
        print(f"{p.expediente}: {'PASS' if passed else 'FAIL'} · propuestos {len(props)} · aceptados {len(accepted)} "
              f"({precision:.0%}) · rechazados {sorted(rejected)} · no encontrados {missed}")
    return 0 if ok else 1


def main(live_run: bool) -> int:
    if live_run:
        return live()
    ok = True
    for c in json.loads((ROOT / "evals/casos.json").read_text(encoding="utf-8")):
        p = extract(ROOT / c["pliego"])
        r = check(p, c["propuesta"])
        esperado = c["esperado"]
        passed = r["aprobado"] == esperado["aprobado"] and \
            sorted({x["id"] for x in r["rechazados"]}) == sorted(esperado.get("rechazados", []))
        ok &= passed
        print(f"{c['id']}: {'PASS' if passed else 'FAIL'} · revisados {r['revisados']} · rechazados {[x['id'] for x in r['rechazados']]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main("--live" in sys.argv))
