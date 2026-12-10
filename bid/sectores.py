"""Which sector to sell to first, from public award data by CPV division (data/sectores.json, with its source).

Four criteria, each scaled from 0 to 5 across the sectors in the file:
- clients: distinct companies that have won contracts, the number of possible customers;
- fragmentation: 100 minus the share of the five largest winners, since a market of many small winners has
  no in-house bid teams to compete with;
- ticket: the average awarded contract, since a bigger contract is worth paying to prepare well;
- price pressure: the median discount, since where bids go far below budget the cost build-up and the
  cash check matter most.
The weights are assumptions in the same file. The answer comes with a sensitivity check: moving any weight
10 points up or down, does the first choice change?
"""
from __future__ import annotations

import json
from pathlib import Path

FILE = Path(__file__).parent.parent / "data/sectores.json"
CRIT = {"clientes": lambda s: s["adjudicatarios"], "fragmentacion": lambda s: 100 - s["top5_pct"],
        "ticket": lambda s: s["ticket_keur"], "presion_precio": lambda s: s["baja_mediana_pct"]}


def _scale(v: list[float]) -> list[float]:
    lo, hi = min(v), max(v)
    return [2.5 if hi == lo else (x - lo) / (hi - lo) * 5 for x in v]


def ranking(data: dict, pesos: dict | None = None) -> list[dict]:
    pesos = pesos or data["pesos"]
    cands = [s for s in data["sectores"] if s["cpv"] != data.get("propio")]
    cols = {k: _scale([f(s) for s in cands]) for k, f in CRIT.items()}
    total = sum(pesos.values()) or 1
    out = [{**s, "puntos": {k: round(cols[k][i], 2) for k in CRIT},
            "score": round(sum(pesos[k] * cols[k][i] for k in CRIT) / total, 2)} for i, s in enumerate(cands)]
    return sorted(out, key=lambda x: -x["score"])


def sensibilidad(data: dict) -> list[dict]:
    first = ranking(data)[0]["cpv"]
    out = []
    for k in data["pesos"]:
        for delta in (10, -10):
            w = {**data["pesos"], k: max(0, data["pesos"][k] + delta)}
            top = ranking(data, w)[0]
            if top["cpv"] != first:
                out.append({"criterio": k, "cambio": delta, "gana": top["nombre"]})
    return out


def informe(path: Path = FILE) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    r = ranking(data)
    return {"ranking": r, "sensibilidad": sensibilidad(data), "pesos": data["pesos"], "fuente": data["fuente"],
            "consultado": data["consultado"], "nota": data["nota"],
            "propio": next(s for s in data["sectores"] if s["cpv"] == data["propio"])}


if __name__ == "__main__":
    inf = informe()
    for i, s in enumerate(inf["ranking"], 1):
        print(i, s["cpv"], s["nombre"], s["score"], s["puntos"])
    print("cambia si:", inf["sensibilidad"])
