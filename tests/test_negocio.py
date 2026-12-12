"""The plan's numbers: computed from the numbered assumptions, and the README quotes the same figures."""
import re
from datetime import date
from pathlib import Path

from bid import negocio

ROOT = Path(__file__).parent.parent
DEMO = {"citas": "0 requisitos sin cita", "carpetas": "4 sectores"}


def test_every_assumption_is_numbered_typed_and_explained():
    data = negocio.cargar()
    ids = [s["id"] for s in data["supuestos"]]
    assert ids == [f"S{i}" for i in range(1, len(ids) + 1)]
    for s in data["supuestos"]:
        assert s["tipo"] in ("dato", "supuesto") and s["por"] and s["bajo"] <= s["valor"] <= s["alto"], s["id"]
        if s["tipo"] == "dato":
            assert re.search(r"\[\d+\]", s["por"]), f"{s['id']} is a fact without a source"


def test_own_use_pays_one_assumption_at_a_time_but_not_with_all_volumes_low():
    inf = negocio.informe(date(2026, 12, 10), DEMO)
    assert inf["uso_propio"]["neto"] > 0 and inf["uso_propio"]["neto_primer_ano"] > 0
    assert all(f["neto_bajo"] > 0 and f["neto_alto"] > 0 for f in inf["sensibilidad"]["filas"])
    assert inf["sensibilidad"]["pesimista"]["neto"] < 0


def test_at_the_market_price_for_search_the_break_even_is_out_of_reach():
    inf = negocio.informe(date(2026, 12, 10), DEMO)
    assert inf["a_precio_de_mercado"]["punto_muerto"] > 100 * inf["servicio"]["punto_muerto"]


def test_gates_are_not_due_before_their_date_and_never_count_the_demo_as_measured():
    antes = negocio.informe(date(2026, 12, 10), DEMO)["gates"]
    assert all(g["estado"].startswith("no vence") for g in antes)
    assert {g["id"] for g in antes if g["en_demo"]} == {"G1", "G4"}
    despues = negocio.informe(date(2027, 2, 1), DEMO)["gates"]
    assert [g["estado"] for g in despues if g["fase"].startswith("0")] == ["vencido, falta la medida"] * 3


def test_the_break_even_gate_uses_the_computed_break_even():
    inf = negocio.informe(date(2026, 12, 10), DEMO)
    g9 = next(g for g in inf["gates"] if g["id"] == "G9")
    assert g9["umbral"] == f"{inf['servicio']['punto_muerto']} o más"


def test_the_readme_quotes_the_computed_figures():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    inf = negocio.informe(date(2026, 12, 10), DEMO)
    for clave, txt in inf["texto"].items():
        assert txt in readme or txt.split(" ", 1)[1] in readme, clave
    assert f"los {len(inf['supuestos'])} supuestos" in readme
    assert f"{inf['servicio']['punto_muerto']} o más" in readme
