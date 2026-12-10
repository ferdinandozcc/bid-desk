---
name: matriz-cumplimiento
description: Cruzar los requisitos de un pliego con la carpeta de evidencias de la empresa y proponer go, go con condiciones o no-go. Usar después de leer-pliego.
---

# Matriz de cumplimiento y go/no-go

1. Lee `segments/<sector>/empresa/evidencias.json`. Si falta una evidencia que el pliego pide, pregúntala antes de suponer nada.
2. Ejecuta `python build.py` y abre la pestaña "Encaje y go/no-go". La decisión la toma el código con estas reglas:
   - una brecha que se puede cerrar al menos 10 días antes del plazo, con su coste, es una condición;
   - una brecha de solvencia sin tiempo se puede cubrir integrando medios externos o en UTE, y es una condición;
   - una brecha sin tiempo y sin alternativa es un no-go, y se registra con su motivo.
3. Redacta para dirección una nota de cinco líneas: la decisión, las condiciones con su coste y su responsable, y la primera fecha que hay que cumplir. Todas las cifras salen de `data/build.json`.
