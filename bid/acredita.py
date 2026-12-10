"""Closing a staff qualification gap by accrediting experience, the hook into the Acredita idea.

When a tender demands that a share of the staff hold a professional certificate, the matrix counts who has it.
For those who do not, this checks who meets the access rules of the accreditation procedure (age, years and hours
worked within the window), from data/acredita.json with its source. Those who qualify can apply now; the rest
need the training hours instead. The answer says whether the gap closes, and when: usually after this tender's
deadline, so it is a plan for the next one.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

FILE = Path(__file__).parent.parent / "data/acredita.json"


def reglas(path: Path = FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def plan(req: dict, emp: dict, r: dict, meses: int, dias_plazo: int | None) -> dict:
    p = req["params"]
    staff = emp.get("auxiliares", [])
    n = len(staff)
    exigidas = math.ceil(p["pct"] / 100 * n)
    con = [s for s in staff if s["certificado"]]
    cert = next((v for k, v in r["certificados"].items() if k.lower() in p["certificado"].lower()
                 or p["certificado"].lower() in k.lower()), None)
    nivel = r["niveles"][cert["nivel"]] if cert else r["niveles"]["2"]
    filas = []
    for s in staff:
        if s["certificado"]:
            continue
        motivos = []
        if s["edad"] < nivel["edad"]:
            motivos.append(f"tiene {s['edad']} años y se piden {nivel['edad']}")
        if s["anios"] < nivel["anios"]:
            motivos.append(f"{s['anios']} años de experiencia y se piden {nivel['anios']}")
        if s["horas_15_anios"] < nivel["horas"]:
            motivos.append(f"{s['horas_15_anios']:,} horas y se piden {nivel['horas']:,}".replace(",", "."))
        filas.append({**s, "puede": not motivos, "motivo": "; ".join(motivos)})
    pueden = [f for f in filas if f["puede"]]
    tras = len(con) + len(pueden)
    return {"exigidas": exigidas, "plantilla": n, "con_certificado": len(con), "faltan": max(0, exigidas - len(con)),
            "pueden_acreditar": len(pueden), "tras_acreditar": tras, "cierra": tras >= exigidas,
            "meses": meses, "a_tiempo": dias_plazo is not None and meses * 30 <= dias_plazo,
            "horas_formacion": cert["horas_formacion_si_no_acredita"] if cert else None,
            "nivel": cert["nivel"] if cert else "2", "requisitos": nivel, "ventana": r["ventana_anios"],
            "filas": filas, "fuente": r["fuente"], "url": r["url"]}
