"""Job summary for the daily watch: what each sector folder would look at today."""
import json

d = json.load(open("data/build.json", encoding="utf-8"))
print(f"## bid-desk, {d['hoy']}\n")
print(f"Fuentes: licitaciones, {d['origen']['licitaciones']}; subvenciones, {d['origen']['subvenciones']}.\n")
for s in d["segmentos"].values():
    lic = [t for t in s["licitaciones"] if t.get("por_cpv")]
    print(f"### {s['segmento']['nombre']}: {len(lic)} licitaciones abiertas por CPV, {len(s['subvenciones'])} convocatoria{'s' if len(s['subvenciones']) != 1 else ''}\n")
    for t in lic[:10]:
        importe = f"{t['importe']:,.0f} €".replace(",", ".") if t.get("importe") else ""
        print(f"- {t['id']} · {t['titulo']} · {t.get('organo') or ''} · {importe} · plazo {t.get('plazo') or ''}")
    print()
