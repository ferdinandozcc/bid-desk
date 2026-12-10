"""After the award: every euro spent, tied to a budget line and a requirement, checked before it is justified.

A line is flagged when its category is not eligible, it falls outside the execution period, it lacks an invoice
or proof of payment, or it is not tied to any requirement of the contract. Categories with a cap (for example
indirect costs as a share of the total) are checked against it, and each category against its budget.
"""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path


def cargar(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [{**r, "importe": float(r["importe"])} for r in csv.DictReader(f)]


def revisar(gastos: list[dict], contrato: dict, reglas: dict) -> dict:
    cats = reglas["categorias"]
    ini, fin = date.fromisoformat(contrato["inicio"]), date.fromisoformat(contrato["fin"])
    lineas, totales = [], {c: 0.0 for c in cats}
    for g in gastos:
        avisos = []
        if g["categoria"] not in cats:
            avisos.append("categoría no elegible")
        if not ini <= date.fromisoformat(g["fecha"]) <= fin:
            avisos.append("fuera del periodo de ejecución")
        for campo in reglas.get("exige", []):
            if not (g.get(campo) or "").strip():
                avisos.append(f"falta {campo.replace('_', ' ')}")
        if not (g.get("requisito") or "").strip() and g["categoria"] != "Costes indirectos":
            avisos.append("no está ligado a ningún requisito del contrato")
        if g["categoria"] in totales and not avisos:
            totales[g["categoria"]] += g["importe"]
        lineas.append({**g, "avisos": avisos})
    justificable = sum(totales.values())
    categorias = []
    for c, regla in cats.items():
        fila = {"categoria": c, "gastado": totales[c], "presupuesto": contrato["presupuesto"].get(c, 0), "avisos": []}
        if fila["gastado"] > fila["presupuesto"]:
            fila["avisos"].append("supera su presupuesto")
        if (tope := regla.get("tope_pct")) is not None and justificable and totales[c] / justificable * 100 > tope:
            exceso = totales[c] - tope / 100 * (justificable - totales[c]) / (1 - tope / 100)
            fila["avisos"].append(f"supera el tope del {tope}% del total; sobran unos {exceso:,.0f} €".replace(",", "."))
        categorias.append(fila)
    bloqueos = sum(1 for linea in lineas if linea["avisos"]) + sum(1 for c in categorias if c["avisos"])
    return {"lineas": lineas, "categorias": categorias, "justificable": justificable,
            "adjudicado": contrato["importe_adjudicado"], "bloqueos": bloqueos, "lista": bloqueos == 0,
            "nota": reglas.get("nota_tope", "")}
