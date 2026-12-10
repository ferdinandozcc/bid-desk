"""Training that a contract demands, paid with the winning company's own FUNDAE credit.

The credit is the vocational training contribution the company paid the year before, times a share that
depends on its size, with a 420 euro minimum (data/fundae.json, with its source). The contribution is estimated
from headcount and average contribution base, which the training company asks for, so both are assumptions here.
"""
from __future__ import annotations

import json
from pathlib import Path

FILE = Path(__file__).parent.parent / "data/fundae.json"


def reglas(path: Path = FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def credito(plantilla: int, base_media: float, r: dict) -> dict:
    cuota = plantilla * base_media * r["cuota_fp_pct"] / 100
    pct = next(t["pct"] for t in r["tramos"] if t["hasta"] is None or plantilla <= t["hasta"])
    return {"cuota_fp": round(cuota), "pct": pct, "credito": round(max(r["minimo"], cuota * pct / 100))}


def plan(item: dict, trabajadores: int, meses: int, sup: dict, r: dict) -> dict | None:
    if not item.get("horas") or not trabajadores:
        return None
    horas_anio = item["horas"] * trabajadores
    coste_anio = horas_anio * sup["tarifa_hora_participante"]
    cr = credito(sup["plantilla"], sup["base_media"], r)
    anios = max(1, meses // 12)
    return {"horas_anio": horas_anio, "coste_anio": round(coste_anio), **cr,
            "cubre_pct": min(100, round(100 * cr["credito"] / coste_anio)) if coste_anio else 100,
            "sobra": max(0, cr["credito"] - round(coste_anio)), "anios": anios,
            "ingreso_contrato": round(coste_anio * anios), "supuestos": sup, "fuente": r["fuente"], "url": r["url"]}
