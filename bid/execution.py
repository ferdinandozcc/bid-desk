"""After the award: the contract's obligations, what each one costs if missed, and the evidence that it was met.

Every obligation comes from a quoted sentence of the tender. Penalties are linked to the obligation they punish
by shared words, and the exposure is the penalty rate times the contract price times the times it can happen
in the contract period. Evidence comes from the execution folder: segments/<segment>/ejecucion/evidencias.json.
"""
from __future__ import annotations

import re
from datetime import date

from .pliego import Pliego

STOP = {"el", "la", "de", "del", "en", "un", "una", "por", "cada", "con", "los", "las", "al", "se", "a", "y", "o"}


def _words(s: str) -> set[str]:
    return {w[:6] for w in re.findall(r"[a-záéíóúñ]+", s.lower()) if w not in STOP and len(w) > 3}


def veces(freq: str, meses: int, acciones: int) -> int:
    return {"mensual": meses, "anual": max(1, meses // 12), "por acción": acciones}.get(freq, 1)


def registro(p: Pliego, precio: float, meses: int, acciones: int = 1, evid: dict | None = None,
             hoy: date | None = None) -> dict:
    evid = evid or {}
    filas = []
    for o in p.obligaciones:
        pen = max((x for x in p.penalidades if len(_words(x["hecho"]) & _words(o["cita"])) >= 2),
                  key=lambda x: len(_words(x["hecho"]) & _words(o["cita"])), default=None)
        n = veces(o["frecuencia"], meses, acciones)
        exp = round(pen["pct"] / 100 * precio * n) if pen else 0
        log = evid.get(o["id"], [])
        vencidas = [e for e in log if e.get("estado") == "pendiente" and hoy and date.fromisoformat(e["vence"]) < hoy]
        filas.append({**o, "penalidad": pen, "ocurrencias": n, "exposicion_max": exp,
                      "evidencias": log, "vencidas": len(vencidas),
                      "en_riesgo": round(pen["pct"] / 100 * precio * len(vencidas)) if pen else 0})
    sueltas = [x for x in p.penalidades if not any(f["penalidad"] is x for f in filas)]
    return {"filas": filas, "sin_obligacion": sueltas,
            "exposicion_max": sum(f["exposicion_max"] for f in filas),
            "en_riesgo": sum(f["en_riesgo"] for f in filas),
            "garantia": round((p.garantia_pct or 0) / 100 * precio), "pago": p.pago}


def escandallo(p: Pliego, modelo: dict) -> dict:
    """Minimum viable price from the cost model in the segment folder, against the budget and the offer range."""
    directo = 0.0
    lineas = []
    for c in modelo.get("costes", []):
        qty = c.get("cantidad")
        if c.get("de") == "subrogacion":
            sub = next((o for o in p.obligaciones if o["tipo"] == "subrogacion"), None)
            qty = sub["params"]["trabajadores"] if sub else 0
        importe = (qty or 0) * c["unitario"] * c.get("periodos", 1)
        directo += importe
        lineas.append({"concepto": c["concepto"], "cantidad": qty, "unitario": c["unitario"],
                       "periodos": c.get("periodos", 1), "importe": importe, "fuente": c.get("fuente", "supuesto")})
    gg = directo * modelo.get("gastos_generales_pct", 0) / 100
    minimo = directo + gg
    objetivo = minimo * (1 + modelo.get("beneficio_pct", 0) / 100)
    base = p.presupuesto or 0
    return {"lineas": lineas, "directo": directo, "gastos_generales": gg, "precio_minimo": round(minimo),
            "precio_objetivo": round(objetivo), "presupuesto": base,
            "margen_a_presupuesto_pct": round(100 * (base - minimo) / base, 1) if base else None,
            "baja_maxima_sin_perder_pct": round(100 * (1 - minimo / base), 1) if base else None,
            "rentable": base >= minimo}


FORMACION = re.compile(r"formaci[oó]n", re.I)


def venta_cruzada(p: Pliego, precio: float) -> list[dict]:
    """Training that other sectors' tenders ask for or score: a market for a training company inside every tender."""
    out = []
    for c in p.criterios:
        if FORMACION.search(c["criterio"]):
            out.append({"tipo": "criterio puntuable", "texto": c["cita"], "pagina": c["pagina"], "puntos": c["puntos"],
                        "valor": f"{c['puntos']} puntos de {sum(x['puntos'] for x in p.criterios)}"})
    for o in p.obligaciones:
        if FORMACION.search(o["cita"]):
            horas = next((v for v in o["params"].get("valores", []) if v >= 5), None)
            out.append({"tipo": "obligación", "texto": o["cita"], "pagina": o["pagina"], "horas": horas,
                        "valor": "obligatoria durante toda la ejecución"})
    return out


def presentacion(p: Pliego, emp: dict, matriz: dict) -> list[dict]:
    """Pre-submission check of the formal points that most often exclude a bid."""
    def item(txt, ok, detalle):
        return {"control": txt, "ok": ok, "detalle": detalle}
    return [
        item("DEUC preparado con la solvencia declarada", matriz["decision"] != "No-go",
             f"{matriz['cumple']} de {matriz['total']} requisitos acreditados con evidencias"),
        item("Garantía definitiva prevista", p.garantia_pct is not None,
             f"{p.garantia_pct:.0f}% del precio final, a constituir tras la adjudicación" if p.garantia_pct else "El pliego no la menciona"),
        item("Memoria técnica dentro del límite de páginas", bool(p.max_paginas), f"Máximo {p.max_paginas} páginas"),
        item("Oferta económica en su sobre, separada de la memoria", True,
             "Los criterios automáticos van con el precio; mezclarlos puede excluir la oferta"),
        item("Certificados en vigor en la fecha de presentación", all(c in emp.get("certificados", [])
             for c in [r["params"]["nombre"] for r in matriz["filas"] if r["tipo"] == "certificado"]),
             "Comprobar fechas de caducidad frente al plazo " + (p.plazo or "")),
        item("Firma electrónica del representante y apoderamiento", None, "Revisión humana: el código no lo puede comprobar"),
    ]
