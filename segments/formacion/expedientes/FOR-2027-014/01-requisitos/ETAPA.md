# Etapa 01-requisitos, Requisitos

- **Lee:** el pliego, en `pliegos/`.
- **Produce:** `requisitos.md`, que escribe el motor con `python build.py`.
- **Aprueba:** Responsable de licitaciones, con `python -m bid.expediente firmar <esta carpeta> "Nombre, cargo"`, que guarda en `firma.json` el nombre, la fecha y la huella del archivo leído.
- **Regla:** Cada requisito lleva su frase literal y su página. Si una cita no está en el pliego, el build falla.

La IA puede redactar y revisar dentro de esta carpeta, con la herramienta que use la empresa. No firma. Si el contenido cambia después de firmar, la huella deja de coincidir y la etapa se reabre.
