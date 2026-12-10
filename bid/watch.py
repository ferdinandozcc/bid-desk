"""Watch public sources for tenders and grants that match a segment.

- Tenders: the Plataforma de Contratación del Sector Público publishes an ATOM feed in the CODICE format,
  updated daily, 500 entries per file with a link to the next one. Entries are matched to a segment by
  CPV code prefix.
- Grants: the BDNS (infosubvenciones.es) publishes calls through a REST API in JSON. Calls are matched by
  keywords in their title.

Parsing ignores XML namespaces on purpose, so a namespace version change in the feed does not break it.
"""
from __future__ import annotations

import json
import urllib.request
import xml.etree.ElementTree as ET

PLACSP_URL = "https://contrataciondelestado.es/sindicacion/sindicacion_643/licitacionesPerfilesContratanteCompleto3.atom"


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _first(el: ET.Element, *path: str) -> ET.Element | None:
    cur: ET.Element | None = el
    for name in path:
        if cur is None:
            return None
        cur = next((c for c in cur.iter() if _local(c.tag) == name and c is not cur), None)
    return cur


def _text(el: ET.Element, *path: str) -> str | None:
    found = _first(el, *path)
    return found.text.strip() if found is not None and found.text else None


def parse_atom(xml: str) -> list[dict]:
    root = ET.fromstring(xml)
    out = []
    for e in (c for c in root if _local(c.tag) == "entry"):
        cpvs = [c.text.strip() for c in e.iter() if _local(c.tag) == "ItemClassificationCode" and c.text]
        amount = _text(e, "BudgetAmount", "TaxExclusiveAmount") or _text(e, "BudgetAmount", "TotalAmount")
        link = next((c.get("href") for c in e if _local(c.tag) == "link"), None)
        out.append({
            "id": _text(e, "ContractFolderID"),
            "titulo": " ".join((_text(e, "ProcurementProject", "Name") or _text(e, "title") or "").split()),
            "organo": _text(e, "LocatedContractingParty", "PartyName", "Name"),
            "importe": float(amount) if amount else None,
            "cpv": cpvs,
            "plazo": _text(e, "TenderSubmissionDeadlinePeriod", "EndDate"),
            "estado": _text(e, "ContractFolderStatusCode"),
            "enlace": link,
        })
    return out


def abiertas(tenders: list[dict], hoy: str) -> list[dict]:
    """Only tenders still open: published (PUB) and with a submission deadline from today on.

    The feed also carries updates to old tenders (awarded, resolved, cancelled), which are useful for award
    history but not for deciding what to bid for today.
    """
    return [t for t in tenders if (t.get("estado") in (None, "PUB")) and (t.get("plazo") or "9999") >= hoy]


def match(tenders: list[dict], segmento: dict) -> list[dict]:
    pref = tuple(segmento.get("cpv", []))
    return [t for t in tenders if pref and any(c.startswith(pref) for c in t["cpv"])]


def parse_bdns(payload: dict | list) -> list[dict]:
    items = payload.get("content", []) if isinstance(payload, dict) else payload
    return [{"id": str(i.get("numeroConvocatoria") or i.get("id")), "titulo": i.get("descripcion"),
             "organo": " · ".join(x for x in (i.get("nivel1"), i.get("nivel2")) if x),
             "fecha": i.get("fechaRecepcion")} for i in items]


def match_bdns(calls: list[dict], segmento: dict) -> list[dict]:
    words = [w.lower() for w in segmento.get("palabras_bdns", [])]
    return [c for c in calls if words and any(w in (c["titulo"] or "").lower() for w in words)]


def fetch(url: str, timeout: float = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "bid-desk (public data reuse)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 (fixed public https URLs)
        return r.read().decode("utf-8")


def fetch_json(url: str, timeout: float = 30) -> dict:
    return json.loads(fetch(url, timeout))


STOP = {"de", "la", "el", "en", "y", "para", "con", "los", "las", "del", "a", "por", "un", "una", "al"}


def _tokens(s: str) -> set[str]:
    import re
    return {w[:6] for w in re.findall(r"[a-záéíóúñ]+", (s or "").lower()) if w not in STOP and len(w) > 3}


def afinidad(tenders: list[dict], descripcion: str, segmento: dict) -> list[dict]:
    """Score every tender against the company's own description, not only its CPV codes.

    Word-stem overlap, so it runs offline; it catches tenders filed under an unexpected CPV. A semantic version with
    embeddings is a bet listed in the README, not a claim.
    """
    base = _tokens(descripcion)
    pref = tuple(segmento.get("cpv", []))
    out = []
    for t in tenders:
        common = base & _tokens(t["titulo"])
        score = round(100 * len(common) / max(1, len(_tokens(t["titulo"]))))
        out.append({**t, "afinidad": score, "por_cpv": any(c.startswith(pref) for c in t["cpv"]) if pref else False})
    return sorted(out, key=lambda x: (-x["por_cpv"], -x["afinidad"]))
