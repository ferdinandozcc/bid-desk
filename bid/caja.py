"""Cash and collection: how long each administration takes to pay, and what that does to a contract you win.

A company that bids rarely fails on margin. It fails on cash: it pays salaries every month and collects weeks
later. The law gives the administration 30 days to approve each certification and 30 more to pay it
(article 198.4 of Ley 9/2017). What each administration really takes is public: the Ministry of Finance
publishes the average payment period (PMP) of every region, the central administration and the largest
city councils every month. That file is data/pmp.json, with its source and month.

Days to collect = days to approve the certification (an assumption in the segment folder) + the payer's PMP.
Peak cash = the monthly cost of the contract times the months it runs before the first collection arrives.
Financing cost = that working capital at the credit rate for the life of the contract, plus the bank guarantee
fee for the guarantee period. Every rate is an assumption in segments/<segment>/segmento.json, shown on the page.
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

from .pliego import Pliego

PMP_FILE = Path(__file__).parent.parent / "data/pmp.json"


def _norm(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def cargar_pmp(path: Path = PMP_FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def pagador(texto: str | None, pmp: dict) -> dict | None:
    """The PMP entry whose name or alias appears in the tender's sentence about the contracting body."""
    if not texto:
        return None
    t = _norm(texto)
    hits = [e for e in pmp["entidades"] if any(_norm(a) in t for a in [e["nombre"], *e.get("alias", [])])]
    return max(hits, key=lambda e: max(len(a) for a in [e["nombre"], *e.get("alias", [])] if _norm(a) in t), default=None)


def calcular(precio: float, coste: float, meses: int, garantia_pct: float, pmp_dias: float, sup: dict,
             tesoreria: float | None) -> dict:
    meses = max(1, meses)
    cobro = sup["dias_aprobacion"] + pmp_dias
    coste_mes = coste / meses
    pico = coste_mes * (1 + cobro / 30)
    anios = (meses * 30 + cobro) / 365
    financiacion = coste_mes * cobro / 30 * sup["interes_anual_pct"] / 100 * anios
    garantia = garantia_pct / 100 * precio
    aval = garantia * sup["aval_anual_pct"] / 100 * (meses + sup["meses_garantia_tras_fin"]) / 12
    margen = precio - coste
    coste_caja = financiacion + aval
    hueco = max(0.0, pico - tesoreria) if tesoreria is not None else None
    if margen <= 0:
        veredicto, color, corto = "Sin margen que proteger: el precio ya no cubre el coste", "r", "Sin margen"
    elif coste_caja >= margen:
        veredicto, color, corto = "Cobrar tarde se come todo el margen", "r", "Pierde dinero"
    elif hueco:
        veredicto, color, corto = "Rentable, pero la caja no llega hasta el primer cobro", "a", "Falta caja"
    elif coste_caja >= margen / 10:
        veredicto, color, corto = f"Rentable, aunque cobrar tarde se come el {100 * coste_caja / margen:.0f}% del margen", "a", "Margen en riesgo"
    else:
        veredicto, color, corto = "La caja aguanta y el coste de cobrar tarde es pequeño", "g", "Cabe en la caja"
    return {"dias_cobro": round(cobro), "coste_mensual": round(coste_mes), "pico_caja": round(pico),
            "coste_financiacion": round(financiacion), "garantia": round(garantia), "coste_aval": round(aval),
            "coste_caja": round(coste_caja), "margen": round(margen),
            "pct_margen": round(100 * coste_caja / margen, 1) if margen > 0 else None,
            "tesoreria": tesoreria, "hueco": round(hueco) if hueco is not None else None,
            "veredicto": veredicto, "color": color, "corto": corto}


def caja(p: Pliego, precio: float, coste: float, meses: int, seg: dict, emp: dict, pmp: dict) -> dict:
    sup = seg["caja"]
    tes = emp.get("tesoreria_disponible")
    quien = pagador(p.pagador, pmp)
    base = calcular(precio, coste, meses, p.garantia_pct or 0, quien["pmp"] if quien else pmp["media_ccaa"], sup, tes)
    otros = sorted(({"nombre": e["nombre"], "tipo": e["tipo"], "pmp": e["pmp"],
                     **calcular(precio, coste, meses, p.garantia_pct or 0, e["pmp"], sup, tes)} for e in pmp["entidades"]),
                   key=lambda x: x["dias_cobro"])
    caben = [o["nombre"] for o in otros if o["color"] == "g"]
    return {"caben": caben, "total_pagadores": len(otros), "pagador": quien, "cita_pagador": p.pagador, "pagina_pagador": p.pagina_pagador, "precio": round(precio),
            "meses": meses, **base, "supuestos": sup, "si_pagara_otro": otros,
            "fuente": pmp["fuente"], "url": pmp["url"], "mes_datos": pmp["mes"]}
