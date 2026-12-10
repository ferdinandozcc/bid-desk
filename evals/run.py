"""Evals for the agent that reads tenders: the citation gate must accept a faithful reading and reject every invention.

  python -m evals.run           # graded on the recorded proposals in evals/casos.json (no API key)
  python -m evals.run --live    # the model reads each tender now, and the same gate grades it (needs ANTHROPIC_API_KEY)
"""
import json
import sys
from pathlib import Path

from bid.pliego import check, extract

ROOT = Path(__file__).resolve().parent.parent


def main(live: bool) -> int:
    ok = True
    for c in json.loads((ROOT / "evals/casos.json").read_text(encoding="utf-8")):
        p = extract(ROOT / c["pliego"])
        if live:
            from bid.agent import propose
            r = check(p, propose(p))
            passed = r["aprobado"]
        else:
            r = check(p, c["propuesta"])
            esperado = c["esperado"]
            passed = r["aprobado"] == esperado["aprobado"] and \
                sorted({x["id"] for x in r["rechazados"]}) == sorted(esperado.get("rechazados", []))
        ok &= passed
        print(f"{c['id']}: {'PASS' if passed else 'FAIL'} · revisados {r['revisados']} · rechazados {[x['id'] for x in r['rechazados']]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main("--live" in sys.argv))
