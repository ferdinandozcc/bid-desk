# Etapa 06-justificacion, Justificación

- **Lee:** `05-ejecucion` firmado y `ejecucion/gastos.csv`.
- **Produce:** `gasto.md`, que escribe el motor con `python build.py`.
- **Aprueba:** Administración, con `python -m bid.expediente firmar <esta carpeta> "Nombre, cargo"`, que guarda en `firma.json` el nombre, la fecha y la huella del archivo leído.
- **Regla:** Cada euro se liga a una partida y a un requisito. Una línea con avisos no se justifica.

La IA puede redactar y revisar dentro de esta carpeta, con la herramienta que use la empresa. No firma. Si el contenido cambia después de firmar, la huella deja de coincidir y la etapa se reabre.
