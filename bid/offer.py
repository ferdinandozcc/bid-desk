"""The economic offer and the technical proposal, checked against the tender's own rules.

- Price score with the proportional formula: score = max points × lowest offer / this offer.
- Abnormally low risk: the tender sets the threshold against the average of the offers, which nobody knows in
  advance, so the check uses an expected average that the bid team states as an assumption.
- Technical proposal outline: one section per criterion judged by value, with a page budget in proportion to
  its points, within the page limit the tender sets.
"""
from __future__ import annotations

from .pliego import Pliego


def precio(p: Pliego, oferta: float, media_esperada_baja_pct: float, mejor_rival_baja_pct: float) -> dict:
    base = p.presupuesto or 0
    crit = next((c for c in p.criterios if c["precio"]), None)
    pts = crit["puntos"] if crit else 0
    baja = round(100 * (1 - oferta / base), 1) if base else 0
    media = base * (1 - media_esperada_baja_pct / 100)
    rival = base * (1 - mejor_rival_baja_pct / 100)
    umbral = media * (1 - (p.baja_pts or 0) / 100) if p.baja_pts is not None else None
    minimo = min(oferta, rival)
    return {"presupuesto": base, "oferta": oferta, "baja_pct": baja, "puntos_max": pts,
            "puntos": round(pts * minimo / oferta, 1) if oferta else 0,
            "umbral_baja_anormal": round(umbral) if umbral else None,
            "riesgo_baja_anormal": umbral is not None and oferta < umbral,
            "supuestos": {"baja media esperada (%)": media_esperada_baja_pct, "baja del mejor rival (%)": mejor_rival_baja_pct}}


def escenarios(p: Pliego, bajas: list[float], media: float, rival: float) -> list[dict]:
    base = p.presupuesto or 0
    return [precio(p, base * (1 - b / 100), media, rival) for b in bajas]


def memoria(p: Pliego) -> dict:
    jv = [c for c in p.criterios if c["tipo"] == "juicio de valor"]
    total = sum(c["puntos"] for c in jv) or 1
    limite = p.max_paginas or 0
    secciones = [{"criterio": c["criterio"], "puntos": c["puntos"],
                  "paginas": max(1, round(limite * 0.9 * c["puntos"] / total)) if limite else None}
                 for c in sorted(jv, key=lambda c: -c["puntos"])]
    return {"limite_paginas": limite, "reserva": max(0, limite - sum(s["paginas"] or 0 for s in secciones)),
            "secciones": secciones,
            "automaticos": [c for c in p.criterios if c["tipo"] == "automático" and not c["precio"]]}
