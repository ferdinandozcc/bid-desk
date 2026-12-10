---
name: leer-pliego
description: Leer un pliego de una licitación o las bases de una convocatoria y extraer los requisitos de solvencia y admisión, cada uno con su cita literal y su página. Usar cuando llega un pliego nuevo a segments/<sector>/pliegos/.
---

# Leer un pliego

1. Si el pliego es un PDF, pásalo a texto y guárdalo como `segments/<sector>/pliegos/<expediente>.md`. Marca el inicio de cada página con `<!-- página N -->`, sin cambiar ni una palabra del texto.
2. Extrae los requisitos con `python -c "from bid.pliego import extract; ..."` o léelos tú. Cada requisito lleva:
   - `tipo`: volumen_negocio, contratos_similares, certificado, acreditacion, clasificacion, personal u otro;
   - `cita`: la frase exacta del pliego, copiada tal cual;
   - `pagina`: el número de la marca de página;
   - `params`: solo números o nombres que estén en la cita.
3. Pasa el control: `check(pliego, requisitos)`. Si rechaza algo, corrige la cita o quita el requisito. **No inventes un requisito que no puedas citar.**
4. Anota también el presupuesto base, el plazo, los criterios con sus puntos, el límite de páginas de la memoria, el umbral de baja anormal y las obligaciones como la subrogación de personal.
5. Ejecuta `python build.py`. Si el control de citas falla, el build sale con error.
