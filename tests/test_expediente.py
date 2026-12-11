import copy
import json
import shutil
from pathlib import Path

import pytest

from bid import expediente

ROOT = Path(__file__).parent.parent
SEG = ROOT / "segments/formacion"
EXP = SEG / "expedientes/FOR-2027-014"


def _datos():
    d = json.loads((ROOT / "data/build.json").read_text(encoding="utf-8"))["segmentos"]["formacion"]
    view = next(v for v in d["pliegos"] if v["expediente"] == "FOR-2027-014")
    aprend = json.loads((SEG / "empresa/aprendizajes.json").read_text(encoding="utf-8"))["lecciones"]
    texto = (SEG / "pliegos/FOR-2027-014.md").read_text(encoding="utf-8")
    return view, d.get("gasto"), aprend, texto


def _copia(tmp_path: Path) -> Path:
    dst = tmp_path / "FOR-2027-014"
    shutil.copytree(EXP, dst)
    return dst


def test_signed_stages_open_the_next_one_and_block_the_rest(tmp_path):
    view, gasto, aprend, texto = _datos()
    est = {e["id"]: e for e in expediente.construir(_copia(tmp_path), view, gasto, aprend, texto)["etapas"]}
    assert [est[k]["estado"] for k in sorted(est)] == ["firmada"] * 4 + ["pendiente", "bloqueada"]
    assert est["03-decision"]["aprobado_por"].startswith("Javier Ortega")
    assert not (tmp_path / "FOR-2027-014/06-justificacion/gasto.md").exists()


def test_a_change_after_signing_reopens_the_stage(tmp_path):
    view, gasto, aprend, texto = _datos()
    otra = copy.deepcopy(view)
    otra["decision_final"]["por"] = "otro motivo"
    est = {e["id"]: e for e in expediente.construir(_copia(tmp_path), otra, gasto, aprend, texto)["etapas"]}
    assert est["02-encaje"]["estado"] == "firmada"
    assert est["03-decision"]["estado"] == "pendiente"
    assert est["03-decision"]["por"] == "El contenido cambió después de firmar"
    assert est["04-oferta"]["estado"] == "bloqueada"


def test_every_requirement_in_the_file_quotes_the_tender_literally():
    texto = (SEG / "pliegos/FOR-2027-014.md").read_text(encoding="utf-8")
    filas = [x for x in (EXP / "01-requisitos/requisitos.md").read_text(encoding="utf-8").splitlines() if x.startswith("| R")]
    assert filas
    for fila in filas:
        cita = fila.split(" | ")[2]
        assert cita in texto, cita


def test_lessons_apply_only_to_their_stage_and_when_the_tender_mentions_them():
    _, _, aprend, texto = _datos()
    assert [a["licitacion"] for a in expediente.lecciones(aprend, "02-encaje", texto)] == ["FOR-2025-019"]
    assert "clasificación" not in texto.lower()
    assert "FOR-2026-007" in (EXP / "04-oferta/oferta.md").read_text(encoding="utf-8")


def test_a_blocked_stage_cannot_be_signed(tmp_path):
    with pytest.raises(SystemExit):
        expediente.firmar(_copia(tmp_path) / "06-justificacion", "Alguien", "2027-06-10")
