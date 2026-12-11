"""The bid file (expediente) as a folder: one subfolder per stage, and a person signs each stage before the next.

The engine writes what each stage produces from data/build.json. A person reads it, edits it if needed and signs
it in that stage's firma.json. The signature records a fingerprint of what was signed, so if the content changes
afterwards the signature stops counting and the stage reopens. Stages after an unsigned one are not written.

The folder is what an auditor would see: what was read, what was decided, who approved it and when.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ETAPAS = [
    {"id": "01-requisitos", "nombre": "Requisitos", "archivo": "requisitos.md",
     "lee": "el pliego, en `pliegos/`", "aprueba": "Responsable de licitaciones",
     "regla": "Cada requisito lleva su frase literal y su página. Si una cita no está en el pliego, el build falla."},
    {"id": "02-encaje", "nombre": "Encaje", "archivo": "matriz.md",
     "lee": "`01-requisitos` firmado y `empresa/evidencias.json`", "aprueba": "Responsable de licitaciones",
     "regla": "Cada requisito queda cumplido o no, con la evidencia que lo prueba o la brecha y cómo cerrarla."},
    {"id": "03-decision", "nombre": "Decisión", "archivo": "decision.md",
     "lee": "`02-encaje` firmado, el escandallo, la caja y `empresa/aprendizajes.json`", "aprueba": "Dirección",
     "regla": "La decisión sale de código. La persona que firma la asume y puede dejar una nota."},
    {"id": "04-oferta", "nombre": "Oferta", "archivo": "oferta.md",
     "lee": "`03-decision` firmado y `empresa/aprendizajes.json`", "aprueba": "Responsable de licitaciones",
     "regla": "El índice de la memoria reparte las páginas según los puntos. Nada se presenta sin el control previo en verde."},
    {"id": "05-ejecucion", "nombre": "Ejecución", "archivo": "obligaciones.md",
     "lee": "`04-oferta` firmado, el contrato y las evidencias de `ejecucion/`", "aprueba": "Coordinación del servicio",
     "regla": "Cada obligación del pliego tiene su evidencia por periodo y la penalidad que arriesga."},
    {"id": "06-justificacion", "nombre": "Justificación", "archivo": "gasto.md",
     "lee": "`05-ejecucion` firmado y `ejecucion/gastos.csv`", "aprueba": "Administración",
     "regla": "Cada euro se liga a una partida y a un requisito. Una línea con avisos no se justifica."},
]


def huella(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def eur(n: float) -> str:
    return f"{n:,.0f} €".replace(",", ".")


def lecciones(aprendizajes: list[dict], etapa: str, texto_pliego: str) -> list[dict]:
    """Lessons from lost bids that apply to this stage of this tender: same stage, and their key is in the tender."""
    t = texto_pliego.lower()
    return [a for a in aprendizajes if a["etapa"] == etapa and a["clave"].lower() in t]


def _lecciones_md(ls: list[dict]) -> str:
    if not ls:
        return ""
    out = ["", "## Lecciones de licitaciones perdidas que aplican aquí", ""]
    out += [f"- **{a['licitacion']}**, perdida el {a['fecha']}. {a['perdimos_por']} Esta vez, {a['leccion'][0].lower() + a['leccion'][1:]}" for a in ls]
    return "\n".join(out) + "\n"


def contenido(etapa: str, v: dict, gasto: dict | None, aprend: list[dict], texto_pliego: str) -> str:
    e = v["expediente"]
    if etapa == "01-requisitos":
        c = v["control_citas"]
        rows = [f"| {r['id']} | {r['tipo'].replace('_', ' ')} | {r['cita']} | {r['pagina']} |" for r in v["requisitos"]]
        return (f"# Requisitos de solvencia de {e}\n\nControl de citas: {'aprobado' if c['aprobado'] else 'NO aprobado'}. "
                f"Cada requisito lleva la frase literal del pliego y su página.\n\n| Id | Tipo | Cita literal | Página |\n|---|---|---|---|\n"
                + "\n".join(rows) + "\n")
    if etapa == "02-encaje":
        m = v["matriz"]
        rows = [f"| {f['id']} | {'Sí' if f['cumple'] else 'No'} | {f['detalle']} |" for f in m["filas"]]
        alt = "".join(f"\n- {a}" for a in m.get("alternativas", []))
        return (f"# Encaje de {e}\n\nCumple {m['cumple']} de {m['total']} requisitos. Resultado de la matriz: **{m['decision']}**.\n\n"
                "| Id | Cumple | Evidencia o brecha |\n|---|---|---|\n" + "\n".join(rows) + "\n"
                + (f"\nCómo cerrar las brechas:{alt}\n" if alt else "")
                + _lecciones_md(lecciones(aprend, etapa, texto_pliego)))
    if etapa == "03-decision":
        d, c, s = v["decision_final"], v["caja"], v["escandallo"]
        return (f"# Decisión sobre {e}\n\n**{d['decision']}.** Motivo: {d['por']}.\n\n"
                f"- Precio mínimo sin perder dinero: {eur(s['precio_minimo'])}.\n"
                f"- Días hasta el primer cobro: {c['dias_cobro']}. Caja que falta hasta entonces: {eur(c['hueco'])}.\n"
                f"- Coste de financiar el cobro: {eur(c['coste_caja'])}, frente a un margen de {eur(c['margen'])}.\n"
                + _lecciones_md(lecciones(aprend, etapa, texto_pliego)))
    if etapa == "04-oferta":
        mem, pres = v["memoria"], v["presentacion"]
        secs = "".join(f"\n| {x['criterio']} | {x['puntos']} | {x['paginas']} |" for x in mem["secciones"])
        auto = "".join(f"\n- {x['criterio']}, {x['puntos']} puntos, página {x['pagina']} del pliego." for x in mem["automaticos"])
        ctl = "".join(f"\n- [{'x' if x['ok'] else ' '}] {x['control']}. {x['detalle']}." for x in pres)
        return (f"# Oferta para {e}\n\n## Índice de la memoria técnica\n\nLímite de {mem['limite_paginas']} páginas, "
                f"con {mem['reserva']} de reserva.\n\n| Criterio | Puntos | Páginas |\n|---|---|---|{secs}\n\n"
                f"Criterios automáticos, fuera de la memoria:{auto}\n\n## Control antes de presentar\n{ctl}\n"
                + _lecciones_md(lecciones(aprend, etapa, texto_pliego)))
    if etapa == "05-ejecucion":
        r = v["registro"]
        rows = []
        for f in r["filas"]:
            pend = [x["periodo"] for x in f.get("evidencias", []) if x["estado"] != "entregado"]
            pen = f.get("penalidad")
            pct = (f"{pen['pct']:g}".replace(".", ",") + "%") if pen else "sin penalidad"
            rows.append(f"| {f['id']} | {f['cita']} | {f['pagina']} | {', '.join(pend) or 'al día'} | {pct} |")
        return (f"# Obligaciones de {e} en ejecución\n\nExposición máxima por penalidades: {eur(r['exposicion_max'])}. "
                f"En riesgo hoy: {eur(r['en_riesgo'])}.\n\n| Id | Obligación (cita literal) | Página | Evidencias pendientes | Penalidad |\n"
                "|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    if etapa == "06-justificacion":
        if not gasto:
            return f"# Justificación de {e}\n\nAún no hay registro de gastos.\n"
        cats = "".join(f"\n| {c['categoria']} | {eur(c['gastado'])} | {eur(c['presupuesto'])} |" for c in gasto["categorias"])
        avis = "".join(f"\n- {x['fecha']}, {x['concepto']}, {eur(x['importe'])}: {'; '.join(x['avisos'])}." for x in gasto["lineas"] if x["avisos"])
        return (f"# Justificación del gasto de {e}\n\nJustificable hoy: {eur(gasto['justificable'])} de {eur(gasto['adjudicado'])} adjudicados.\n\n"
                f"| Partida | Gastado | Presupuesto |\n|---|---|---|{cats}\n\nLíneas que no se pueden justificar todavía:{avis or ' ninguna.'}\n")
    raise ValueError(etapa)


def _etapa_md(et: dict) -> str:
    return (f"# Etapa {et['id']}, {et['nombre']}\n\n- **Lee:** {et['lee']}.\n- **Produce:** `{et['archivo']}`, que escribe el motor con `python build.py`.\n"
            f"- **Aprueba:** {et['aprueba']}, con `python -m bid.expediente firmar <esta carpeta> \"Nombre, cargo\"`, "
            "que guarda en `firma.json` el nombre, la fecha y la huella del archivo leído.\n"
            f"- **Regla:** {et['regla']}\n\nLa IA puede redactar y revisar dentro de esta carpeta, con la herramienta que use la empresa. "
            "No firma. Si el contenido cambia después de firmar, la huella deja de coincidir y la etapa se reabre.\n")


def construir(carpeta: Path, v: dict, gasto: dict | None, aprend: list[dict], texto_pliego: str) -> dict:
    """Write each stage up to the first one that isn't validly signed. Returns the state of every stage."""
    carpeta.mkdir(parents=True, exist_ok=True)
    estado, abierta = [], True
    for et in ETAPAS:
        d = carpeta / et["id"]
        d.mkdir(exist_ok=True)
        (d / "ETAPA.md").write_text(_etapa_md(et), encoding="utf-8")
        fpath = d / "firma.json"
        firma = json.loads(fpath.read_text(encoding="utf-8")) if fpath.exists() else None
        if not fpath.exists():
            fpath.write_text(json.dumps({"aprobado_por": None, "fecha": None, "huella": None, "nota": ""},
                                        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        out = d / et["archivo"]
        if not abierta:
            out.unlink(missing_ok=True)
            estado.append({**_pub(et), "estado": "bloqueada", "por": "Falta la firma de una etapa anterior"})
            continue
        texto = contenido(et["id"], v, gasto, aprend, texto_pliego)
        out.write_text(texto, encoding="utf-8")
        h = huella(texto)
        if firma and firma.get("aprobado_por") and firma.get("huella") == h:
            estado.append({**_pub(et), "estado": "firmada", "aprobado_por": firma["aprobado_por"], "fecha": firma["fecha"],
                           "nota": firma.get("nota", ""), "huella": h})
        else:
            cambiada = bool(firma and firma.get("aprobado_por"))
            estado.append({**_pub(et), "estado": "pendiente", "huella": h,
                           "por": "El contenido cambió después de firmar" if cambiada else "Esperando la firma"})
            abierta = False
    (carpeta / "ESTADO.md").write_text(_estado_md(v["expediente"], estado), encoding="utf-8")
    return {"expediente": v["expediente"], "etapas": estado}


def _pub(et: dict) -> dict:
    return {"id": et["id"], "nombre": et["nombre"], "archivo": et["archivo"], "aprueba": et["aprueba"]}


def _estado_md(exp: str, estado: list[dict]) -> str:
    rows = []
    for s in estado:
        quien = f"{s['aprobado_por']}, {s['fecha']}" if s["estado"] == "firmada" else s.get("por", "")
        rows.append(f"| [{s['id']}]({s['id']}/) | {s['estado']} | {quien} |")
    return (f"# Expediente {exp}\n\nEscrito por `python build.py`. Cada etapa es una carpeta con lo que lee, lo que produce y "
            "quién la aprueba. Una etapa sin firma bloquea las siguientes.\n\n| Etapa | Estado | Firmada por o motivo |\n|---|---|---|\n"
            + "\n".join(rows) + "\n\nEl expediente, las firmas y las personas son ficticios.\n")


def firmar(etapa_dir: Path, quien: str, fecha: str, nota: str = "") -> dict:
    """Sign a stage: records who, when, and the fingerprint of the file they read."""
    et = next(e for e in ETAPAS if e["id"] == etapa_dir.name)
    archivo = etapa_dir / et["archivo"]
    if not archivo.exists():
        raise SystemExit(f"{etapa_dir.name} aún no tiene {et['archivo']}: falta firmar una etapa anterior o ejecutar python build.py")
    firma = {"aprobado_por": quien, "fecha": fecha, "huella": huella(archivo.read_text(encoding="utf-8")), "nota": nota}
    (etapa_dir / "firma.json").write_text(json.dumps(firma, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return firma


if __name__ == "__main__":
    import sys
    from datetime import date

    if len(sys.argv) < 4 or sys.argv[1] != "firmar":
        raise SystemExit('Uso: python -m bid.expediente firmar <carpeta de la etapa> "Nombre, cargo" [nota]')
    print(firmar(Path(sys.argv[2]), sys.argv[3], date.today().isoformat(), " ".join(sys.argv[4:])))
