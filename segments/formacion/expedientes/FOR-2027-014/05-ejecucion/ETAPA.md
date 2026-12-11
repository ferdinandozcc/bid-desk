# Etapa 05-ejecucion, Ejecución

- **Lee:** `04-oferta` firmado, el contrato y las evidencias de `ejecucion/`.
- **Produce:** `obligaciones.md`, que escribe el motor con `python build.py`.
- **Aprueba:** Coordinación del servicio, con `python -m bid.expediente firmar <esta carpeta> "Nombre, cargo"`, que guarda en `firma.json` el nombre, la fecha y la huella del archivo leído.
- **Regla:** Cada obligación del pliego tiene su evidencia por periodo y la penalidad que arriesga.

La IA puede redactar y revisar dentro de esta carpeta, con la herramienta que use la empresa. No firma. Si el contenido cambia después de firmar, la huella deja de coincidir y la etapa se reabre.
