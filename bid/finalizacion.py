"""Students who will finish: each training action against the completion rate the contract demands.

A student finishes when they attend at least the minimum share of sessions (75% is the usual rule, and FUNDAE
uses it for subsidised training). The projection is plain arithmetic, so anyone can check it: sessions attended
so far, plus the remaining sessions at the rate of the student's last three. A student is lost when even
attending every remaining session would not reach the minimum, and at risk when they can still make it but are
not on course to. Attendance comes from segments/<segment>/ejecucion/asistencia.json.
"""
from __future__ import annotations


def alumno(asistencia: list[int], sesiones: int, minimo: float) -> dict:
    hechas, asistidas = len(asistencia), sum(asistencia)
    resto = sesiones - hechas
    recientes = asistencia[-3:] or [1]
    ritmo = sum(recientes) / len(recientes)
    proyectada = (asistidas + resto * ritmo) / sesiones
    maxima = (asistidas + resto) / sesiones
    estado = "termina" if proyectada >= minimo else "en riesgo" if maxima >= minimo else "perdido"
    return {"asistidas": asistidas, "hechas": hechas, "proyectada_pct": round(100 * proyectada), "estado": estado,
            "faltas_seguidas": next((i for i, x in enumerate(reversed(asistencia)) if x), hechas)}


def acciones(datos: dict, minimo_pct: float, tasa_exigida_pct: float, precio_alumno: float) -> dict:
    out = []
    for a in datos["acciones"]:
        als = [{"id": x["id"], **alumno(x["asistencia"], a["sesiones"], minimo_pct / 100)} for x in a["alumnos"]]
        hechas = max((x["hechas"] for x in als), default=0)
        n = len(als)
        termina = sum(1 for x in als if x["estado"] == "termina")
        riesgo = [x for x in als if x["estado"] == "en riesgo"]
        perdidos = sum(1 for x in als if x["estado"] == "perdido")
        tasa = round(100 * termina / n) if n else 0
        tasa_rescate = round(100 * (termina + len(riesgo)) / n) if n else 0
        if hechas == 0:
            estado = "sin empezar"
        elif hechas == a["sesiones"]:
            estado = "cumple" if tasa >= tasa_exigida_pct else "incumplida"
        elif tasa >= tasa_exigida_pct:
            estado = "en camino"
        elif tasa_rescate >= tasa_exigida_pct:
            estado = "rescatable"
        else:
            estado = "no llega"
        out.append({"accion": a["accion"], "sesiones": a["sesiones"], "hechas": hechas, "alumnos": n, "termina": termina,
                    "en_riesgo": [x["id"] for x in sorted(riesgo, key=lambda x: x["proyectada_pct"])], "perdidos": perdidos,
                    "tasa_proyectada": tasa, "tasa_si_rescata": tasa_rescate, "estado": estado,
                    "importe_en_juego": round(len(riesgo) * precio_alumno),
                    "detalle_riesgo": [x for x in als if x["estado"] == "en riesgo"]})
    vivas = [x for x in out if x["estado"] in ("en camino", "rescatable", "no llega")]
    return {"acciones": out, "minimo_asistencia_pct": minimo_pct, "tasa_exigida_pct": tasa_exigida_pct,
            "precio_alumno": round(precio_alumno), "en_riesgo": sum(len(x["en_riesgo"]) for x in vivas),
            "rescatables": [x["accion"] for x in out if x["estado"] == "rescatable"],
            "no_llegan": [x["accion"] for x in out if x["estado"] in ("no llega", "incumplida")],
            "importe_en_juego": sum(x["importe_en_juego"] for x in vivas), "nota": datos.get("nota", "")}
