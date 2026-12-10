"""What public award history says: who can lend you the solvency you lack, and where competition is thin.

Both read the same data, the award results that the Plataforma de Contratación publishes with each tender
(winner, amount, number of offers received). The demo uses a fictional sample with that shape.
"""
from __future__ import annotations

from collections import defaultdict
from statistics import mean, median


def _seg(awards: list[dict], cpv: list[str]) -> list[dict]:
    pref = tuple(cpv)
    return [a for a in awards if a["cpv"].startswith(pref)]


def socios(awards: list[dict], cpv: list[str], gaps: list[dict], hoy_anio: int, excluir: str = "") -> list[dict]:
    """Rank companies that already meet the solvency requirements we miss, from their awarded contracts.

    A candidate covers a 'contratos_similares' gap if it won at least that many contracts of at least that amount
    in the window, and a 'volumen_negocio' gap if its awarded amount in its best year reaches the threshold
    (a lower bound on its turnover from public work alone).
    """
    by: dict[str, list[dict]] = defaultdict(list)
    for a in _seg(awards, cpv):
        if a["adjudicatario"] != excluir:
            by[a["adjudicatario"]].append(a)
    out = []
    for empresa, wins in by.items():
        cubre, pruebas = [], []
        for g in gaps:
            p = g["params"]
            if g["tipo"] == "contratos_similares":
                ok = [w for w in wins if w["anio"] >= hoy_anio - p["anios"] and w["importe_adjudicado"] >= p["importe_minimo"]]
                if len(ok) >= p["numero"]:
                    cubre.append(g["id"])
                    pruebas += [w["expediente"] for w in ok[: p["numero"]]]
            elif g["tipo"] == "volumen_negocio":
                per_year: dict[int, float] = defaultdict(float)
                for w in wins:
                    per_year[w["anio"]] += w["importe_adjudicado"]
                if max(per_year.values(), default=0) >= p["minimo"]:
                    cubre.append(g["id"])
        if cubre:
            organos = sorted({w["organo"] for w in wins})
            out.append({"empresa": empresa, "cubre": cubre, "contratos": len(wins),
                        "importe_total": sum(w["importe_adjudicado"] for w in wins), "pruebas": pruebas,
                        "organos": organos})
    return sorted(out, key=lambda x: (-len(x["cubre"]), -x["contratos"], -x["importe_total"]))


def competencia(awards: list[dict], cpv: list[str]) -> dict:
    """Competition by contracting body: offers received and discount won with, to find thin-competition niches."""
    rows = _seg(awards, cpv)
    by: dict[str, list[dict]] = defaultdict(list)
    for a in rows:
        by[a["organo"]].append(a)
    organos = []
    for org, xs in by.items():
        solo = sum(1 for x in xs if x["ofertas"] == 1)
        organos.append({"organo": org, "contratos": len(xs), "ofertas_media": round(mean(x["ofertas"] for x in xs), 1),
                        "un_solo_licitador_pct": round(100 * solo / len(xs)), "baja_media": round(mean(x["baja_pct"] for x in xs), 1),
                        "importe": sum(x["importe_adjudicado"] for x in xs)})
    organos.sort(key=lambda o: (o["ofertas_media"], -o["importe"]))
    bajas = sorted(x["baja_pct"] for x in rows)
    p75 = bajas[int(0.75 * (len(bajas) - 1))] if bajas else 0
    return {"contratos": len(rows), "ofertas_mediana": median(x["ofertas"] for x in rows) if rows else 0,
            "baja_media": round(mean(bajas), 1) if bajas else 0, "baja_p75": p75, "organos": organos}
