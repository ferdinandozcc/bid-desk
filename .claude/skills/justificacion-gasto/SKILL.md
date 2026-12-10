---
name: justificacion-gasto
description: Revisar el registro de gastos de un contrato o subvención adjudicada antes de preparar la cuenta justificativa. Usar cuando se actualiza segments/<sector>/ejecucion/gastos.csv.
---

# Justificación del gasto

1. Cada línea de `gastos.csv` tiene fecha, concepto, partida, importe, factura, justificante de pago y el requisito del contrato al que responde.
2. Ejecuta `python build.py` y abre "Trazabilidad del gasto". El código marca:
   - partidas no elegibles según `segmento.json`;
   - gastos fuera del periodo de ejecución;
   - facturas o justificantes que faltan;
   - gastos que no se ligan a ningún requisito;
   - partidas por encima de su presupuesto o de su tope.
3. Prepara la lista de acciones: qué documento falta, de quién y para cuándo. No cambies importes para que cuadren; si una partida supera su tope, el exceso no se justifica.
