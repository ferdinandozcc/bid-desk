"""Compliance matrix: each requirement of the tender against the company's evidence folder, then go or no-go.

The evidence folder is the tenant: segments/<segment>/empresa/evidencias.json. The gap catalogue, with the
days and cost to close each gap, is in segments/<segment>/segmento.json. Selling the tool to a new segment
means adding a folder, not changing this code.
"""
from __future__ import annotations

import math
from datetime import date

from .pliego import Pliego

BUFFER_DIAS = 10


def _ultimos(emp: dict, anios: int, hoy: date) -> list[dict]:
    return [c for c in emp.get("contratos", []) if c["anio"] >= hoy.year - anios]


def evaluar(req: dict, emp: dict, hoy: date) -> tuple[bool, str]:
    t, p = req["tipo"], req["params"]
    if t == "volumen_negocio":
        mejor = max(emp.get("volumen_negocio", {}).values(), default=0)
        return mejor >= p["minimo"], f"Mejor ejercicio {mejor:,.0f} € frente a {p['minimo']:,.0f} € exigidos".replace(",", ".")
    if t == "contratos_similares":
        ok = [c for c in _ultimos(emp, p["anios"], hoy) if c["importe"] >= p["importe_minimo"]]
        return len(ok) >= p["numero"], f"{len(ok)} de {p['numero']} contratos de al menos {p['importe_minimo']:,.0f} €".replace(",", ".")
    if t == "certificado":
        tiene = p["nombre"] in emp.get("certificados", [])
        return tiene, "Certificado en vigor" if tiene else "No consta en la carpeta de evidencias"
    if t == "acreditacion":
        tiene = any(p["registro"].lower() in a.lower() or a.lower() in p["registro"].lower() for a in emp.get("acreditaciones", []))
        return tiene, "Inscripción en vigor" if tiene else "No consta la inscripción"
    if t == "clasificacion":
        tiene = p["codigo"] in emp.get("clasificaciones", [])
        return tiene, f"Clasificación {p['codigo']} {'en vigor' if tiene else 'no consta'}"
    if t == "personal":
        best = max((s["anios"] for s in emp.get("personal", []) if s["rol"] == p["rol"]), default=0)
        return best >= p["anios"], f"{p['rol'].capitalize()} con {best} años frente a {p['anios']} exigidos"
    if t == "cualificacion_plantilla":
        staff = emp.get("auxiliares", [])
        exigidas = math.ceil(p["pct"] / 100 * len(staff))
        tienen = sum(1 for s in staff if s["certificado"])
        return tienen >= exigidas, f"{tienen} de {len(staff)} {p['rol']} con el certificado; el pliego exige {exigidas}"
    return False, "Tipo de requisito sin regla: revisar a mano"


def brecha(req: dict, seg: dict) -> dict:
    cat = seg.get("brechas", {}).get(req["tipo"], {})
    if req["tipo"] == "certificado":
        cat = cat.get(req["params"]["nombre"], {})
    return {"dias": cat.get("dias"), "coste": cat.get("coste"), "alternativa": cat.get("alternativa")}


def matriz(p: Pliego, emp: dict, seg: dict, hoy: date) -> dict:
    dias_plazo = (date.fromisoformat(p.plazo) - hoy).days if p.plazo else None
    filas, motivos = [], []
    for r in p.requisitos:
        d = r.as_dict()
        ok, detalle = evaluar(d, emp, hoy)
        fila = {**d, "cumple": ok, "detalle": detalle}
        if not ok:
            b = brecha(d, seg)
            a_tiempo = b["dias"] is not None and dias_plazo is not None and b["dias"] <= dias_plazo - BUFFER_DIAS
            fila["brecha"] = {**b, "a_tiempo": a_tiempo}
            if not a_tiempo and not b["alternativa"]:
                motivos.append(f"{d['cita'].rstrip('.')}: no se puede cerrar antes del plazo")
            elif not a_tiempo:
                fila["brecha"]["via"] = b["alternativa"]
        filas.append(fila)
    abiertas = [f for f in filas if not f["cumple"]]
    con_alternativa = [f for f in abiertas if f["brecha"].get("via")]
    decision = "No-go" if motivos else ("Go con condiciones" if abiertas else "Go")
    return {"expediente": p.expediente, "dias_plazo": dias_plazo, "filas": filas, "decision": decision,
            "motivos": motivos, "cumple": len(filas) - len(abiertas), "total": len(filas),
            "coste_brechas": sum((f["brecha"]["coste"] or 0) for f in abiertas if f["brecha"]["a_tiempo"]),
            "alternativas": [f["brecha"]["via"] for f in con_alternativa]}
