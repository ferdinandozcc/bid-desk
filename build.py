"""Rebuild everything from the folders, from watching the sources to justifying the spend.

  python build.py                 # sample data in data/sample, no network
  BID_LIVE=1 python build.py      # live PLACSP feed and BDNS, falls back to the samples if unreachable

Writes data/build.json and docs/index.html. Exits 1 if any extracted requirement or obligation fails the
citation check.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date
from pathlib import Path

from bid import (
    acredita,
    caja,
    execution,
    expediente,
    finalizacion,
    fundae,
    ledger,
    market,
    matrix,
    negocio,
    offer,
    sectores,
    watch,
)
from bid.pliego import check, extract

HOY = date.fromisoformat(os.getenv("BID_HOY", "2026-12-10"))
ROOT = Path(__file__).parent
PMP = caja.cargar_pmp()
ACR = acredita.reglas()
FUN = fundae.reglas()
VENTA = json.loads((ROOT / "segments/formacion/segmento.json").read_text(encoding="utf-8"))["venta_fundae"]
BDNS_URL = os.getenv("BDNS_URL", "https://www.infosubvenciones.es/bdnstrans/api/convocatorias/busqueda?page=0&pageSize=50")


def _json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def sources() -> tuple[list[dict], list[dict], list[dict], dict]:
    origen = {"licitaciones": "una muestra ficticia con el formato de la PLACSP", "subvenciones": "una muestra ficticia con el formato de la BDNS",
              "adjudicaciones": "muestra ficticia con la forma de los resultados de la PLACSP"}
    tenders = watch.parse_atom((ROOT / "data/sample/placsp-muestra.atom").read_text(encoding="utf-8"))
    calls = watch.parse_bdns(_json(ROOT / "data/sample/bdns-muestra.json"))
    awards = _json(ROOT / "data/sample/adjudicaciones-muestra.json")
    if os.getenv("BID_LIVE"):
        try:
            tenders = watch.parse_atom(watch.fetch(watch.PLACSP_URL))
            origen["licitaciones"] = f"la PLACSP en vivo, {HOY.isoformat()}"
        except Exception as e:  # the page must still build when a source is down
            origen["licitaciones"] += f" (PLACSP no disponible: {type(e).__name__})"
        try:
            calls = watch.parse_bdns(watch.fetch_json(BDNS_URL))
            origen["subvenciones"] = f"la BDNS en vivo, {HOY.isoformat()}"
        except Exception as e:
            origen["subvenciones"] += f" (BDNS no disponible: {type(e).__name__})"
    return tenders, calls, awards, origen


def pliego_view(p, emp: dict, seg: dict, awards: list[dict], segname: str, ejec: dict | None) -> dict:
    mat = matrix.matriz(p, emp, seg, HOY)
    comp = market.competencia(awards, seg["cpv"])
    media, rival = comp["baja_media"], comp["baja_p75"]
    gaps = [f for f in mat["filas"] if not f["cumple"] and f["tipo"] in ("contratos_similares", "volumen_negocio")]
    esc = execution.escandallo(p, seg["escandallo"])
    precio_ref = (p.presupuesto or 0) * (1 - media / 100)
    meses = int(seg.get("meses_contrato", 24)) if not ejec else ejec["meses"]
    reg = execution.registro(p, ejec["importe_adjudicado"] if ejec else precio_ref, meses,
                             ejec["acciones"] if ejec else 12, ejec.get("_evid") if ejec else None,
                             date.fromisoformat(ejec["hoy_ejecucion"]) if ejec else None)
    vc = execution.venta_cruzada(p, precio_ref) if segname != "formacion" else []
    sub = next((o for o in p.obligaciones if o["tipo"] == "subrogacion"), None)
    plantilla = sub["params"]["trabajadores"] if sub else len(emp.get("auxiliares", []))
    for v in vc:
        if v.get("horas") and plantilla:
            v["horas_totales"] = v["horas"] * plantilla * max(1, meses // 12)
            v["trabajadores"] = plantilla
            v["fundae"] = fundae.plan(v, plantilla, meses, VENTA, FUN)
    acr = [acredita.plan(f, emp, ACR, seg.get("acredita", {}).get("meses_hasta_resolver", 9), mat["dias_plazo"])
           for f in mat["filas"] if f["tipo"] == "cualificacion_plantilla" and not f["cumple"]]
    fin = None
    if ejec and ejec.get("_asist") and seg.get("finalizacion"):
        ob = next((o for o in p.obligaciones if "tasa de finalización" in o["cita"].lower()), None)
        tasa = next((v for v in (ob["params"]["valores"] if ob else []) if 50 <= v <= 100), 75)
        alumnos = sum(len(a["alumnos"]) for a in ejec["_asist"]["acciones"])
        fin = {**finalizacion.acciones(ejec["_asist"], seg["finalizacion"]["minimo_asistencia_pct"], tasa,
                                       ejec["importe_adjudicado"] / max(1, alumnos)),
               "obligacion": ob, "nota_regla": seg["finalizacion"]["nota"], "hoy": ejec.get("hoy_ejecucion")}
    if ejec:
        precio, origen_precio = ejec["importe_adjudicado"], "el importe adjudicado"
    elif precio_ref >= esc["precio_minimo"]:
        precio, origen_precio = precio_ref, "el presupuesto menos la baja media del sector"
    else:
        precio = min(esc["precio_objetivo"], p.presupuesto or 0)
        origen_precio = "el precio objetivo del escandallo, porque con la baja media del sector se perdería dinero"
    cj = {**caja.caja(p, precio, esc["precio_minimo"], meses, seg, emp, PMP), "origen_precio": origen_precio}
    es = lambda x: f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")  # noqa: E731
    if mat["decision"] == "No-go":
        final = {"decision": "No-go", "por": "falta un requisito de solvencia que no da tiempo a cubrir" + ("" if esc["rentable"] else
                 ", y además el coste mínimo supera el presupuesto")}
    elif not esc["rentable"]:
        final = {"decision": "No-go", "por": "el coste mínimo supera el presupuesto, así que ganar sería perder dinero"}
    elif esc["baja_maxima_sin_perder_pct"] < media:
        final = {"decision": "Go solo por la parte técnica",
                 "por": f"sin perder dinero el precio solo puede bajar un {es(esc['baja_maxima_sin_perder_pct'])}%, "
                        f"y las ofertas del sector bajan de media un {es(media)}%"}
    elif mat["decision"] == "Go con condiciones":
        via = ("la brecha de solvencia se cubre con un socio" if any("UTE" in x or "solvencia" in x for x in mat["alternativas"])
               else "la brecha de plantilla se cubre adscribiendo personal que ya tiene el certificado")
        final = {"decision": mat["decision"], "por": (via + ", y el precio deja margen"
                                                      if mat["alternativas"] else
                                                      "las brechas se cierran antes del plazo, y el precio deja margen")}
    else:
        final = {"decision": mat["decision"], "por": "cumple la solvencia y el precio deja margen"}
    quien = _de(cj["pagador"]["nombre"]) if cj["pagador"] else "de esta administración"
    if final["decision"] != "No-go" and cj["margen"] > 0 and cj["coste_caja"] >= cj["margen"]:
        final = {"decision": "No-go", "por": f"con lo que tarda en pagar {quien[3:] if quien.startswith('de ') else quien}, financiar el cobro se come todo el margen"}
    elif final["decision"] != "No-go" and cj["hueco"]:
        final = {"decision": "Go con condiciones" if final["decision"] == "Go" else final["decision"],
                 "por": final["por"] + f". Antes de firmar hay que cubrir {_eur(cj['hueco'])} de caja hasta el primer cobro, "
                        f"porque con el plazo de pago {quien} se cobra a unos {cj['dias_cobro']} días"}
    elif final["decision"] != "No-go" and cj["pct_margen"] and cj["pct_margen"] >= 10:
        final = {**final, "por": final["por"] + f". Además, cobrar a {cj['dias_cobro']} días se come "
                                                f"el {cj['pct_margen']:.0f}% del margen"}
    return {
        "decision_final": final,
        "expediente": p.expediente, "presupuesto": p.presupuesto, "plazo": p.plazo,
        "requisitos": [r.as_dict() for r in p.requisitos], "criterios": p.criterios, "obligaciones": p.obligaciones,
        "penalidades": p.penalidades, "garantia_pct": p.garantia_pct, "pago": p.pago, "control_citas": check(p),
        "matriz": mat, "socios": market.socios(awards, seg["cpv"], gaps, HOY.year), "brechas_socio": gaps,
        "precio": offer.escenarios(p, [5, 10, 15, 20, 25], media, rival),
        "supuestos_precio": {"baja media histórica (%)": media, "baja del percentil 75 (%)": rival,
                             "contratos en la muestra": comp["contratos"]},
        "baja_pts": p.baja_pts, "memoria": offer.memoria(p), "escandallo": esc, "registro": reg,
        "venta_cruzada": vc, "caja": cj, "acredita": acr[0] if acr else None, "finalizacion": fin, "presentacion": execution.presentacion(p, emp, mat),
        "deuc": [{"apartado": "Parte IV, criterios de selección", "requisito": f["cita"], "declaracion": f["detalle"]}
                 for f in mat["filas"] if f["cumple"]]}


def _de(nombre: str) -> str:
    if nombre.startswith(("Ayuntamiento", "Gobierno", "Principado")):
        return "del " + nombre
    if nombre.startswith(("Administración", "Comunidad", "Región", "Junta", "Xunta", "Generalitat")):
        return "de la " + nombre
    return "de " + nombre


def _eur(n: float) -> str:
    return f"{n:,.0f} €".replace(",", ".")


def main() -> int:
    tenders, calls, awards, origen = sources()
    total = len(tenders)
    tenders = watch.abiertas(tenders, HOY.isoformat())
    origen["licitaciones"] += f", con {len(tenders)} abiertas de {total} entradas del feed"
    out: dict = {"hoy": HOY.isoformat(), "origen": origen, "segmentos": {}, "mercado_sectores": sectores.informe()}
    failed = False
    for d in sorted((ROOT / "segments").iterdir()):
        seg, emp = _json(d / "segmento.json"), _json(d / "empresa/evidencias.json")
        ejec = None
        if (d / "ejecucion/contrato.json").exists():
            ejec = _json(d / "ejecucion/contrato.json")
            if (d / "ejecucion/evidencias.json").exists():
                ejec["_evid"] = _json(d / "ejecucion/evidencias.json")
            if (d / "ejecucion/asistencia.json").exists():
                ejec["_asist"] = _json(d / "ejecucion/asistencia.json")
        entry: dict = {"segmento": seg, "empresa": emp["empresa"], "descripcion": emp.get("descripcion", ""),
                       "licitaciones": watch.afinidad(tenders, emp.get("descripcion", ""), seg)[:6],
                       "subvenciones": watch.match_bdns(calls, seg), "competencia": market.competencia(awards, seg["cpv"]),
                       "pliegos": []}
        for f in sorted((d / "pliegos").glob("*.md")):
            p = extract(f)
            mine = ejec if ejec and ejec["expediente"] == p.expediente else None
            view = pliego_view(p, emp, seg, awards, d.name, mine)
            failed |= not view["control_citas"]["aprobado"]
            entry["pliegos"].append(view)
        if seg.get("gasto") and (d / "ejecucion/gastos.csv").exists() and ejec:
            entry["gasto"] = {"contrato": {k: v for k, v in ejec.items() if not k.startswith("_")},
                              **ledger.revisar(ledger.cargar(d / "ejecucion/gastos.csv"), ejec, seg["gasto"])}
        aprend = _json(d / "empresa/aprendizajes.json")["lecciones"] if (d / "empresa/aprendizajes.json").exists() else []
        entry["expedientes"] = []
        for carpeta in sorted(x for x in (d / "expedientes").glob("*") if x.is_dir()) if (d / "expedientes").exists() else []:
            view = next(v for v in entry["pliegos"] if v["expediente"] == carpeta.name)
            texto = (d / "pliegos" / f"{carpeta.name}.md").read_text(encoding="utf-8")
            entry["expedientes"].append({**expediente.construir(carpeta, view, entry.get("gasto"), aprend, texto),
                                         "carpeta": str(carpeta.relative_to(ROOT))})
        out["segmentos"][d.name] = entry
    pliegos = [p for s in out["segmentos"].values() for p in s["pliegos"]]
    sin_cita = sum(len(p["control_citas"].get("rechazados", [])) for p in pliegos)
    demo = {"citas": f"{sin_cita} requisitos sin cita en los {len(pliegos)} pliegos de la demo" if not sin_cita else None,
            "carpetas": f"{len(out['segmentos'])} sectores, cada uno en su carpeta, con el mismo motor"}
    out["negocio"] = negocio.informe(HOY, demo)
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data/build.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    html = (ROOT / "bid/dashboard.html").read_text(encoding="utf-8")
    (ROOT / "docs/index.html").write_text(html.replace("/*DATA*/null", json.dumps(out, ensure_ascii=False, default=str)),
                                          encoding="utf-8")
    for k, s in out["segmentos"].items():
        print(k, [(p["expediente"], p["matriz"]["decision"], p["escandallo"]["rentable"], len(p["socios"]),
                   p["control_citas"]["aprobado"]) for p in s["pliegos"]])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
