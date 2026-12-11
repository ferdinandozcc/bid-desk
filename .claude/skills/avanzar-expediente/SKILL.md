---
name: avanzar-expediente
description: Avanzar un expediente de licitación a su siguiente etapa. Usar cuando una persona quiere revisar, completar o preparar para firma la etapa pendiente de segments/<sector>/expedientes/<id>/.
---

# Avanzar un expediente

1. Lee `ESTADO.md` del expediente. Trabaja solo en la primera etapa pendiente. Las bloqueadas no se tocan.
2. Lee el `ETAPA.md` de esa etapa. Dice qué leer, qué se produce y quién la aprueba.
3. Ejecuta `python build.py` para que el motor escriba el archivo de la etapa con los datos actuales.
4. Revisa ese archivo contra lo que la etapa lee. Señala lo que falte o no cuadre, con la cita y la página del pliego cuando aplique. Las cifras y las decisiones no se cambian a mano, se corrigen en los datos de las carpetas y se vuelve a ejecutar el build.
5. Si la etapa es de encaje, decisión u oferta, comprueba que las lecciones de `empresa/aprendizajes.json` que aparecen se han tenido en cuenta.
6. Deja a la persona un resumen de lo revisado y qué tiene que mirar antes de firmar. **No firmes.** Firma la persona que indica `ETAPA.md`, con `python -m bid.expediente firmar <carpeta de la etapa> "Nombre, cargo"`.
