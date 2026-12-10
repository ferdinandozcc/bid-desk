"""The engine on the three demo folders: citations, fit, partners, price, obligations, spend and cross-sell."""
import json
from datetime import date
from pathlib import Path

from bid import caja, execution, ledger, market, matrix, offer, sectores, watch
from bid.pliego import check, extract

ROOT = Path(__file__).parent.parent
HOY = date(2026, 12, 10)


def seg(name):
    d = ROOT / "segments" / name
    p = extract(next((d / "pliegos").glob("*.md")))
    return p, json.loads((d / "segmento.json").read_text()), json.loads((d / "empresa/evidencias.json").read_text())


AWARDS = json.loads((ROOT / "data/sample/adjudicaciones-muestra.json").read_text())


def test_every_requirement_and_obligation_quotes_the_document():
    for name in ("formacion", "limpieza", "tic"):
        p, _, _ = seg(name)
        assert p.requisitos and p.obligaciones and check(p)["aprobado"], name


def test_a_made_up_requirement_is_rejected():
    p, _, _ = seg("formacion")
    fake = [{"id": "X1", "tipo": "volumen_negocio", "cita": "Volumen anual de negocios de 1.000.000 euros.", "pagina": 2,
             "params": {"minimo": 1000000}}]
    assert check(p, fake)["rechazados"][0]["motivo"] == "la cita no aparece en esa página"


def test_a_number_not_in_the_quote_is_rejected():
    p, _, _ = seg("formacion")
    r = p.requisitos[0].as_dict()
    r["params"] = {"minimo": 999999}
    assert "no está en la cita" in check(p, [r])["rechazados"][0]["motivo"]


def test_extracts_the_clauses_that_cost_money():
    p, _, _ = seg("limpieza")
    assert p.presupuesto == 640000 and p.garantia_pct == 5 and p.baja_pts == 15
    assert next(o for o in p.obligaciones if o["tipo"] == "subrogacion")["params"]["trabajadores"] == 14
    assert {x["pct"] for x in p.penalidades} == {0.5, 1.0}


def test_fit_decisions_match_the_tree():
    decisions = {n: matrix.matriz(*seg(n)[:1], seg(n)[2], seg(n)[1], HOY)["decision"] for n in ("formacion", "limpieza", "tic")}
    assert decisions == {"formacion": "Go con condiciones", "limpieza": "No-go", "tic": "Go"}


def test_no_go_records_its_reason():
    p, s, e = seg("limpieza")
    m = matrix.matriz(p, e, s, HOY)
    assert "ISO 14001" in m["motivos"][0]


def test_partners_cover_the_missing_solvency_with_proof():
    p, s, e = seg("formacion")
    m = matrix.matriz(p, e, s, HOY)
    gaps = [f for f in m["filas"] if not f["cumple"] and f["tipo"] == "contratos_similares"]
    found = market.socios(AWARDS, s["cpv"], gaps, HOY.year)
    assert found and all(len(x["pruebas"]) >= 2 for x in found)
    assert all(any(a["expediente"] == e and a["importe_adjudicado"] >= 50000 for a in AWARDS) for x in found for e in x["pruebas"])


def test_competition_radar_sorts_by_fewest_offers():
    c = market.competencia(AWARDS, ["805"])
    medias = [o["ofertas_media"] for o in c["organos"]]
    assert medias == sorted(medias) and c["contratos"] == 16


def test_cost_build_up_flags_a_contract_that_loses_money():
    p, s, _ = seg("limpieza")
    e = execution.escandallo(p, s["escandallo"])
    assert not e["rentable"] and e["precio_minimo"] - e["presupuesto"] == 170000


def test_price_score_and_abnormally_low_risk():
    p, _, _ = seg("formacion")
    rows = offer.escenarios(p, [10, 25], 12.0, 15.0)
    assert rows[0]["puntos"] < rows[0]["puntos_max"] and not rows[0]["riesgo_baja_anormal"]
    assert rows[1]["riesgo_baja_anormal"]


def test_obligations_register_exposure_and_overdue_evidence():
    p, _, _ = seg("formacion")
    ev = json.loads((ROOT / "segments/formacion/ejecucion/evidencias.json").read_text())
    r = execution.registro(p, 132000, 5, 12, ev, date(2027, 6, 10))
    o1 = next(f for f in r["filas"] if f["id"] == "O1")
    assert o1["exposicion_max"] == 6600 and o1["vencidas"] == 1 and r["en_riesgo"] == 1320 + 3960


def test_spend_ledger_blocks_what_cannot_be_justified():
    s = json.loads((ROOT / "segments/formacion/segmento.json").read_text())
    c = json.loads((ROOT / "segments/formacion/ejecucion/contrato.json").read_text())
    r = ledger.revisar(ledger.cargar(ROOT / "segments/formacion/ejecucion/gastos.csv"), c, s["gasto"])
    avisos = {a for linea in r["lineas"] for a in linea["avisos"]}
    assert {"categoría no elegible", "falta justificante pago"} <= avisos and not r["lista"]
    assert any("tope del 10%" in a for cat in r["categorias"] for a in cat["avisos"])


def test_training_demand_is_found_in_other_sectors():
    p, _, _ = seg("limpieza")
    vc = execution.venta_cruzada(p, 500000)
    assert {v["tipo"] for v in vc} == {"criterio puntuable", "obligación"}


def test_watch_matches_by_cpv_and_description():
    t = watch.parse_atom((ROOT / "data/sample/placsp-muestra.atom").read_text())
    _, s, e = seg("formacion")
    assert [x["id"] for x in watch.match(t, s)] == ["FOR-2027-014", "FOR-2027-019"]
    assert watch.afinidad(t, e["descripcion"], s)[0]["por_cpv"]


def test_evals_catch_every_invention():
    from evals.run import main
    assert main(live_run=False) == 0


def test_a_malformed_proposal_is_rejected_not_a_crash():
    p, _, _ = seg("formacion")
    r = check(p, [{"id": "M1", "tipo": "certificado", "cita": "x", "pagina": 2, "params": ["ISO 9001"]},
                  {"id": "M2", "cita": "x", "pagina": "dos", "params": {}}])
    assert [x["motivo"] for x in r["rechazados"]] == ["formato no válido", "página no válida"]


def test_only_open_tenders_are_kept():
    t = [{"id": "A", "estado": "PUB", "plazo": "2027-01-10"}, {"id": "B", "estado": "PUB", "plazo": "2022-01-12"},
         {"id": "C", "estado": "ADJ", "plazo": "2027-02-01"}, {"id": "D", "estado": None, "plazo": None}]
    assert [x["id"] for x in watch.abiertas(t, "2026-12-10")] == ["A", "D"]


PMP = caja.cargar_pmp()


def test_the_payer_comes_from_a_quoted_sentence_and_real_payment_data():
    p, _, _ = seg("formacion")
    assert p.pagador in p.paginas[p.pagina_pagador]
    assert caja.pagador(p.pagador, PMP)["nombre"] == "Canarias"
    assert caja.pagador("El órgano de contratación pertenece al Ayuntamiento de Madrid.", PMP)["nombre"] == "Ayuntamiento de Madrid"
    assert PMP["mes"] and PMP["url"].startswith("https://www.hacienda.gob.es")


def test_slower_payers_need_more_cash_and_cost_more():
    sup = {"dias_aprobacion": 30, "interes_anual_pct": 6, "aval_anual_pct": 1, "meses_garantia_tras_fin": 12}
    rapido = caja.calcular(120000, 90000, 6, 5, 12, sup, 40000)
    lento = caja.calcular(120000, 90000, 6, 5, 52, sup, 40000)
    assert rapido["dias_cobro"] == 42 and lento["dias_cobro"] == 82
    assert lento["pico_caja"] > rapido["pico_caja"] and lento["coste_caja"] > rapido["coste_caja"]
    assert lento["hueco"] == lento["pico_caja"] - 40000 and lento["color"] == "a"


def test_cash_that_eats_the_whole_margin_is_a_no_go():
    sup = {"dias_aprobacion": 30, "interes_anual_pct": 30, "aval_anual_pct": 1, "meses_garantia_tras_fin": 12}
    r = caja.calcular(100000, 98000, 12, 5, 60, sup, None)
    assert r["coste_caja"] >= r["margen"] and r["color"] == "r"


def test_the_go_decision_includes_cash():
    d = json.loads((ROOT / "data/build.json").read_text())
    f = d["segmentos"]["formacion"]["pliegos"][0]
    assert f["caja"]["hueco"] > 0 and "caja hasta el primer cobro" in f["decision_final"]["por"]


def test_sector_ranking_excludes_the_home_sector_and_reports_its_sensitivity():
    inf = sectores.informe()
    cpvs = [s["cpv"] for s in inf["ranking"]]
    assert "80" not in cpvs and len(cpvs) == len(set(cpvs))
    assert inf["ranking"][0]["score"] >= inf["ranking"][-1]["score"]
    assert all(set(s["puntos"]) == set(sectores.CRIT) for s in inf["ranking"])
    data = json.loads(sectores.FILE.read_text())
    assert sectores.ranking(data, {"clientes": 1, "fragmentacion": 0, "ticket": 0, "presion_precio": 0})[0]["cpv"] == "79"


def test_staff_qualification_is_read_with_its_quote_and_checked_against_the_staff():
    p, s, e = seg("dependencia")
    req = next(r for r in p.requisitos if r.tipo == "cualificacion_plantilla")
    assert req.params["pct"] == 80 and check(p)["aprobado"]
    m = matrix.matriz(p, e, s, HOY)
    fila = next(f for f in m["filas"] if f["tipo"] == "cualificacion_plantilla")
    assert not fila["cumple"] and "8 de 14" in fila["detalle"] and m["decision"] == "Go con condiciones"


def test_accrediting_experience_closes_the_staff_gap_but_not_before_this_deadline():
    from bid import acredita
    p, s, e = seg("dependencia")
    m = matrix.matriz(p, e, s, HOY)
    fila = next(f for f in m["filas"] if f["tipo"] == "cualificacion_plantilla")
    plan = acredita.plan(fila, e, acredita.reglas(), 9, m["dias_plazo"])
    assert (plan["exigidas"], plan["con_certificado"], plan["pueden_acreditar"]) == (12, 8, 4)
    assert plan["cierra"] and not plan["a_tiempo"]
    assert {f["id"] for f in plan["filas"] if not f["puede"]} == {"A13", "A14"}


def test_completion_flags_students_at_risk_and_lost():
    from bid import finalizacion
    assert finalizacion.alumno([1] * 10, 20, 0.75)["estado"] == "termina"
    assert finalizacion.alumno([1] * 6 + [0] * 4, 20, 0.75)["estado"] == "en riesgo"
    assert finalizacion.alumno([0] * 6, 20, 0.75)["estado"] == "perdido"
    d = json.loads((ROOT / "data/build.json").read_text())
    f = d["segmentos"]["formacion"]["pliegos"][0]["finalizacion"]
    assert f["tasa_exigida_pct"] == 75 and f["en_riesgo"] > 0 and f["rescatables"]


def test_fundae_credit_follows_the_size_bands_and_the_minimum():
    from bid import fundae
    r = fundae.reglas()
    assert fundae.credito(9, 20000, r)["pct"] == 100 and fundae.credito(10, 20000, r)["pct"] == 75
    assert fundae.credito(60, 20000, r)["pct"] == 60 and fundae.credito(300, 20000, r)["pct"] == 50
    assert fundae.credito(2, 1000, r)["credito"] == 420
