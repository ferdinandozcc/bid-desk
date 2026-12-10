---
name: nuevo-sector
description: Dar de alta un sector o un cliente nuevo en bid-desk creando su carpeta. Usar cuando se ofrece la herramienta a otro tipo de empresa que licita.
---

# Nuevo sector o cliente

1. Copia `segments/formacion` a `segments/<nuevo>`.
2. En `segmento.json` cambia:
   - `cpv`: los prefijos CPV que vigilar en la Plataforma de Contratación;
   - `palabras_bdns`: palabras clave de subvenciones, o una lista vacía;
   - `brechas`: los certificados y requisitos típicos del sector, con los días y el coste de cerrarlos;
   - `gasto`: las partidas elegibles y sus topes, o `null` si aún no aplica.
3. Rellena `empresa/evidencias.json` con las evidencias del cliente.
4. Añade un pliego real o de prueba en `pliegos/` y ejecuta `python build.py` y `python -m pytest`.

El motor no cambia. Si un sector necesita un tipo de requisito nuevo, se añade una regla en `bid/pliego.py` y su evaluación en `bid/matrix.py`, con su test.
