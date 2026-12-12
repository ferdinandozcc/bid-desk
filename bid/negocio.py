"""The numbers behind the plan: what has to be true for bid-desk to pay, in two views, from numbered assumptions.

data/negocio.json holds every assumption (S1, S2...) with its range and whether it is a sourced fact or a guess,
and the gates (G1, G2...) that replace the guesses with measurements, each with a due date.

- Own use: the company's own bids. Hours saved against what it costs to run, and how many extra contracts
  a year would pay for it on their own.
- Service: selling it to companies in other sectors. Margin per client, the break-even number of paying
  clients, and what happens at the market's price for search.

The model never computes these. Every figure on the page and in the README comes from this file.
"""
from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

FILE = Path(__file__).parent.parent / "data/negocio.json"
HORAS_DIA = 8


def cargar(path: Path = FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _vals(data: dict, cambios: dict | None = None) -> dict:
    v = {s["clave"]: s["valor"] for s in data["supuestos"]}
    return {**v, **(cambios or {})}


def uso_propio(v: dict) -> dict:
    horas = v["pliegos_al_ano"] * v["horas_por_pliego"] * v["ahorro_tiempo"]
    ahorro = horas * v["coste_hora"]
    coste = v["horas_mantenimiento_mes"] * 12 * v["coste_hora"] + v["pliegos_al_ano"] * v["credito_por_pliego"]
    puesta = v["horas_puesta_en_marcha"] * v["coste_hora"]
    margen_contrato = v["contrato_medio"] * v["margen_contrato"]
    horas_con = v["horas_por_pliego"] * (1 - v["ahorro_tiempo"])
    return {"horas_ahorradas": round(horas), "ahorro": round(ahorro), "coste": round(coste), "neto": round(ahorro - coste),
            "puesta_en_marcha": round(puesta), "neto_primer_ano": round(ahorro - coste - puesta),
            "pliegos_mas_mismo_equipo": round(horas / horas_con) if horas_con else None,
            "margen_contrato": round(margen_contrato),
            "contratos_para_pagar": round((coste + puesta) / margen_contrato, 2),
            "horas_por_pliego_para_pagar": round((coste + puesta) / (v["pliegos_al_ano"] * v["coste_hora"]), 1)}


def servicio(v: dict, precio: float | None = None, coste_fijo: float | None = None) -> dict:
    precio = v["precio_mes"] if precio is None else precio
    fijo = v["coste_fijo_ano"] if coste_fijo is None else coste_fijo
    variable = v["pliegos_cliente_mes"] * v["credito_por_pliego"] + v["horas_soporte_cliente_mes"] * v["coste_hora"]
    margen = precio - variable
    alta = v["dias_alta_cliente"] * HORAS_DIA * v["coste_hora"] + v["coste_captar_cliente"]
    valor_cliente = v["pliegos_cliente_mes"] * 12 * v["horas_por_pliego"] * v["ahorro_tiempo"] * v["coste_hora"]
    return {"precio": precio, "coste_fijo": fijo, "variable_mes": round(variable), "margen_mes": round(margen),
            "alta": round(alta), "meses_recuperar_alta": round(alta / margen, 1) if margen > 0 else None,
            "punto_muerto": math.ceil(fijo / (margen * 12)) if margen > 0 else None,
            "valor_cliente_ano": round(valor_cliente),
            "precio_sobre_valor_pct": round(precio * 12 / valor_cliente * 100) if valor_cliente else None}


def sensibilidad(data: dict) -> dict:
    """Each assumption at its low and high end, one at a time, against the two answers that matter."""
    base = _vals(data)
    filas = []
    for s in data["supuestos"]:
        if s["bajo"] == s["alto"]:
            continue
        lo, hi = _vals(data, {s["clave"]: s["bajo"]}), _vals(data, {s["clave"]: s["alto"]})
        filas.append({"id": s["id"], "nombre": s["nombre"], "bajo": s["bajo"], "alto": s["alto"],
                      "neto_bajo": uso_propio(lo)["neto"], "neto_alto": uso_propio(hi)["neto"],
                      "pm_bajo": servicio(lo)["punto_muerto"], "pm_alto": servicio(hi)["punto_muerto"]})
    filas.sort(key=lambda f: -abs(f["neto_alto"] - f["neto_bajo"]))
    juntos = {k: sup_k["bajo"] for sup_k in data["supuestos"] for k in [sup_k["clave"]]
              if k in ("pliegos_al_ano", "horas_por_pliego", "ahorro_tiempo")}
    pesimista = uso_propio(_vals(data, juntos))
    sup = {s["clave"]: s for s in data["supuestos"]}
    precios = sorted({sup["precio_mercado_busqueda"]["valor"], sup["precio_mes"]["bajo"], base["precio_mes"], sup["precio_mes"]["alto"]})
    fijos = [sup["coste_fijo_ano"]["bajo"], base["coste_fijo_ano"], sup["coste_fijo_ano"]["alto"]]
    rejilla = [{"precio": p, "puntos": [servicio(base, p, f)["punto_muerto"] for f in fijos]} for p in precios]
    return {"filas": filas, "rejilla": {"fijos": fijos, "precios": rejilla},
            "pesimista": {"supuestos": ["S1", "S2", "S3"], "neto": pesimista["neto"], "neto_primer_ano": pesimista["neto_primer_ano"]}}


def gates(data: dict, hoy: date, demo: dict, punto_muerto: int | None) -> list[dict]:
    out = []
    for g in data["gates"]:
        umbral = f"{punto_muerto} o más" if g["umbral"] == "punto_muerto" else g["umbral"]
        vence = date.fromisoformat(g["vence"])
        en_demo = demo.get(g["demo"]) if g["demo"] else None
        if hoy >= vence:
            estado = "vencido, falta la medida"
        elif en_demo:
            estado = "no vence aún, cumple en la demo"
        else:
            estado = "no vence aún"
        out.append({**g, "umbral": umbral, "estado": estado, "en_demo": en_demo})
    return out


def _e(n: float, paso: int = 100) -> str:
    """Rounded euros, as a person would say them: 8.400 €, not 8.397 €."""
    r = round(n / paso) * paso
    return f"{r:,.0f} €".replace(",", ".").replace("-", "−")


def texto(up: dict, sv: dict, mp: dict, sens: dict) -> dict:
    """The rounded figures the page and the README quote. The exact ones stay in the data."""
    fila = {f["id"]: f for f in sens["filas"]}
    a150 = next(r for r in sens["rejilla"]["precios"] if r["precio"] == 150)["puntos"][1]
    cada = 1 / up["contratos_para_pagar"]
    return {"horas_para_pagar": f"unas {round(up['horas_por_pliego_para_pagar'])} horas por pliego",
            "neto": f"unos {_e(up['neto'])} al año", "neto_primer_ano": f"unos {_e(up['neto_primer_ano'])} el primer año",
            "pliegos_mas": f"{up['pliegos_mas_mismo_equipo']} pliegos más al año con el mismo equipo",
            "punto_muerto": f"{sv['punto_muerto']} clientes de pago", "margen_mes": f"unos {_e(sv['margen_mes'], 10)} al mes",
            "meses_alta": f"unos {round(sv['meses_recuperar_alta'])} meses",
            "mercado": f"más de {mp['punto_muerto'] // 100 * 100:,} clientes".replace(",", "."),
            "margen_contrato": f"{_e(up['margen_contrato'])} de margen",
            "cada": f"uno cada {int(cada)} o {int(cada) + 1} años",
            "s1": f"de unos {_e(fila['S1']['neto_bajo'])} a unos {_e(fila['S1']['neto_alto'])}",
            "a150": f"harían falta {a150} clientes", "s11": f"con 4 horas de soporte por cliente, {fila['S11']['pm_alto']}",
            "pesimista": f"pierde unos {_e(-sens['pesimista']['neto'])} al año"}


def informe(hoy: date, demo: dict, path: Path = FILE) -> dict:
    data = cargar(path)
    v = _vals(data)
    sv = servicio(v)
    mercado = servicio(v, precio=v["precio_mercado_busqueda"])
    up, sens = uso_propio(v), sensibilidad(data)
    return {"nota": data["nota"], "supuestos": data["supuestos"], "uso_propio": up, "servicio": sv,
            "a_precio_de_mercado": mercado, "sensibilidad": sens, "texto": texto(up, sv, mercado, sens),
            "gates": gates(data, hoy, demo, sv["punto_muerto"])}


if __name__ == "__main__":
    inf = informe(date.today(), {})
    print("uso propio", inf["uso_propio"])
    print("servicio", inf["servicio"])
    print("a 49 €/mes", inf["a_precio_de_mercado"])
    for f in inf["sensibilidad"]["filas"]:
        print(f)
    print(inf["sensibilidad"]["rejilla"])
