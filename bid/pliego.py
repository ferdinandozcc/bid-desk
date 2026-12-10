"""Read a tender document (pliego) into requirements, each with the exact sentence and page it comes from.

The extractor is plain code, so it runs offline and in CI. An AI agent can do the same job on a real PDF
(see .claude/skills/leer-pliego); either way, `check()` is the gate: a requirement whose quote is not
literally in the document, or whose numbers are not in its quote, is rejected.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

PAGE = re.compile(r"<!-- página (\d+) -->")


@dataclass
class Req:
    id: str
    tipo: str            # volumen_negocio | contratos_similares | certificado | acreditacion | clasificacion | personal | cualificacion_plantilla
    cita: str            # the exact sentence from the document
    pagina: int
    params: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class Pliego:
    expediente: str
    paginas: dict[int, str]
    presupuesto: float | None = None
    plazo: str | None = None
    requisitos: list[Req] = field(default_factory=list)
    criterios: list[dict] = field(default_factory=list)
    max_paginas: int | None = None
    baja_pts: float | None = None
    garantia_pct: float | None = None
    pago: str | None = None
    pagador: str | None = None
    pagina_pagador: int | None = None
    obligaciones: list[dict] = field(default_factory=list)
    penalidades: list[dict] = field(default_factory=list)


def _num(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def pages(text: str) -> dict[int, str]:
    parts = PAGE.split(text)
    out = {0: parts[0]}
    for i in range(1, len(parts), 2):
        out[int(parts[i])] = parts[i + 1]
    return out


def sentences(page: str) -> list[str]:
    out = []
    for line in page.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out += [s.strip() for s in re.split(r"(?<=\.)\s+(?=[A-ZÁÉÍÓÚ])", line) if s.strip()]
    return out


RULES = [
    ("cualificacion_plantilla", re.compile(
        r"Al menos el (\d+)% de (?:las|los) (\w+) adscrit\w+ al servicio deberá estar en posesión del "
        r"(certificado de profesionalidad de [^.]+)", re.I),
     lambda m: {"pct": int(m.group(1)), "rol": m.group(2), "certificado": m.group(3)}),
    ("volumen_negocio", re.compile(r"volumen anual de negocios.*?igual o superior a ([\d.]+) euros", re.I),
     lambda m: {"minimo": _num(m.group(1))}),
    ("contratos_similares", re.compile(
        r"al menos (\d+) contratos de igual o similar naturaleza en los últimos (\d+) años, cada uno por importe "
        r"igual o superior a ([\d.]+) euros", re.I),
     lambda m: {"numero": int(m.group(1)), "anios": int(m.group(2)), "importe_minimo": _num(m.group(3))}),
    ("certificado", re.compile(r"certificado (?:de conformidad con el )?(ISO \d{4,5}|Esquema Nacional de Seguridad, categoría \w+)"),
     lambda m: {"nombre": m.group(1)}),
    ("acreditacion", re.compile(r"inscrita en el (registro de [^.]+?) en las especialidades", re.I),
     lambda m: {"registro": m.group(1)}),
    ("clasificacion", re.compile(r"clasificación en el grupo ([A-Z]), subgrupo (\d)", re.I),
     lambda m: {"codigo": f"{m.group(1)}{m.group(2)}"}),
    ("personal", re.compile(r"(coordinador|responsable|jefe de proyecto)\b.*?experiencia mínima de (\d+) años", re.I),
     lambda m: {"rol": m.group(1).lower(), "anios": int(m.group(2))}),
]
CRIT = re.compile(r"^-\s*(.+?): hasta (\d+) puntos, (.+?)\.$")


def extract(path: str | Path) -> Pliego:
    text = Path(path).read_text(encoding="utf-8")
    pg = pages(text)
    exp = re.search(r"Expediente ([A-Z]+-\d{4}-\d{3})", text)
    p = Pliego(expediente=exp.group(1) if exp else Path(path).stem, paginas=pg)
    n = 0
    for num, page in pg.items():
        for line in page.splitlines():
            m = CRIT.match(line.strip())
            if m:
                tipo = "juicio de valor" if "juicio de valor" in m.group(3) else "automático"
                p.criterios.append({"criterio": m.group(1), "puntos": int(m.group(2)), "tipo": tipo,
                                    "precio": m.group(1).lower() == "precio", "pagina": num, "cita": line.strip()[2:]})
        for s in sentences(page):
            if s.startswith("- "):
                continue
            if (m := re.search(r"presupuesto base de licitación asciende a ([\d.]+) euros", s)):
                p.presupuesto = _num(m.group(1))
            if (m := re.search(r"finaliza el (\d{4}-\d{2}-\d{2})", s)):
                p.plazo = m.group(1)
            if (m := re.search(r"extensión máxima de (\d+) páginas", s)):
                p.max_paginas = int(m.group(1))
            if (m := re.search(r"inferior en más de (\d+) puntos porcentuales a la media", s)):
                p.baja_pts = float(m.group(1))
            if (m := re.search(r"subrogarse en el personal.*?(\d+) trabajadores", s)):
                p.obligaciones.append({"id": f"O{len(p.obligaciones) + 1}", "tipo": "subrogacion", "cita": s, "pagina": num,
                                       "frecuencia": "desde el inicio", "params": {"trabajadores": int(m.group(1))}})
            if (m := re.search(r"garantía definitiva del (\d+)%", s)):
                p.garantia_pct = float(m.group(1))
            if (m := re.search(r"El pago se realizará mediante (.+?)\.$", s)):
                p.pago = m.group(1)
            if re.match(r"^El órgano de contratación pertenece a(?:l)? ", s):
                p.pagador, p.pagina_pagador = s, num
            if (m := re.search(r"^(.+?) se penalizará con el ([\d,]+)% del precio del contrato por cada (.+?)\.$", s)):
                p.penalidades.append({"id": f"P{len(p.penalidades) + 1}", "hecho": m.group(1), "pct": _num(m.group(2)),
                                      "por": m.group(3), "cita": s, "pagina": num})
            elif re.match(r"^(El adjudicatario (presentará|comunicará|resolverá|deberá)|La tasa de finalización)", s) \
                    and "garantía" not in s and "subrogarse" not in s:
                freq = ("mensual" if "mensual" in s else "anual" if "anual" in s else
                        "por acción" if "cada acción" in s else "por incidencia" if "incidencia" in s else "continua")
                nums = [int(x) for x in re.findall(r"\d+", s)]
                p.obligaciones.append({"id": f"O{len(p.obligaciones) + 1}", "tipo": "ejecucion", "cita": s, "pagina": num,
                                       "frecuencia": freq, "params": {"valores": nums}})
            for tipo, rx, params in RULES:
                if (m := rx.search(s)):
                    n += 1
                    p.requisitos.append(Req(f"R{n}", tipo, s, num, params(m)))
                    break
    return p


def _same_values(expected: dict, got: dict) -> bool:
    """Numbers must be equal; names may differ in case or detail ("coordinador" and "coordinador del servicio")."""
    for k, v in expected.items():
        g = got.get(k)
        if isinstance(v, int | float):
            if not isinstance(g, int | float) or float(g) != float(v):
                return False
        elif not isinstance(g, str) or (v.lower() not in g.lower() and g.lower() not in v.lower()):
            return False
    return True


def check(p: Pliego, reqs: list[dict] | None = None) -> dict:
    """Every requirement must quote the document literally, and every number it uses must be in its quote."""
    reqs = reqs if reqs is not None else [r.as_dict() for r in p.requisitos] + p.obligaciones
    bad = []
    for r in reqs:
        if not isinstance(r, dict) or not isinstance(r.get("params", {}), dict) or not isinstance(r.get("cita", ""), str):
            bad.append({"id": r.get("id") if isinstance(r, dict) else None, "motivo": "formato no válido"})
            continue
        try:
            page = p.paginas.get(int(r.get("pagina", -1)), "")
        except (TypeError, ValueError):
            bad.append({"id": r.get("id"), "motivo": "página no válida"})
            continue
        quote = r.get("cita", "")
        if not quote or quote not in page:
            bad.append({"id": r.get("id"), "motivo": "la cita no aparece en esa página"})
            continue
        digits = set(re.findall(r"\d+", quote.replace(".", "")))
        values = [x for v in r.get("params", {}).values() for x in (v if isinstance(v, list) else [v])]
        missing = [v for v in values if isinstance(v, int | float) and str(int(v)) not in digits]
        for v in missing:
            bad.append({"id": r.get("id"), "motivo": f"el número {v} no está en la cita"})
        rule = next(((rx, fn) for t, rx, fn in RULES if t == r.get("tipo")), None)
        if rule and not missing and (m := rule[0].search(quote)) and not _same_values(rule[1](m), r.get("params", {})):
            bad.append({"id": r.get("id"), "motivo": "los valores no corresponden a lo que dice la cita"})
    return {"aprobado": not bad, "rechazados": bad, "revisados": len(reqs)}
