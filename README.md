# bid-desk

<a href="https://ferdinandozcc.github.io/bid-desk/"><img src="docs/hero.gif" alt="bid-desk en ocho pantallas, del caso a la formación dentro de otras licitaciones" width="100%"></a>

Licitaciones y subvenciones con agentes, carpetas y skills. Encuentra las oportunidades, lee las reglas citando cada frase, dice si encajan, calcula la oferta, comprueba que la caja aguanta hasta el primer cobro y, después de ganar, sigue cada obligación y cada euro.

**[▶ Abrir la demo](https://ferdinandozcc.github.io/bid-desk/)** · funciona en el móvil, sin instalar nada · las empresas, pliegos e importes de la demo son ficticios

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/scorecard-dark.svg"><img src="docs/readme/scorecard-light.svg" alt="7 horas por pliego bastan para pagarla, de las 40 que suponemos que cuesta hoy. 9 clientes de pago, vendida como servicio, cubren media jornada de una persona. 4 sectores, cada uno una carpeta, vender a uno nuevo no obliga a rehacer el producto. 16 supuestos numerados, cada cifra del plan sale de ellos y se puede discutir." width="100%"></picture>

Este repositorio es un caso de negocio con su prueba de concepto. Una empresa usa bid-desk primero en sus propias licitaciones y después lo vende como servicio a empresas de otros sectores que también licitan.

## Cómo funciona

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/flow-dark.svg"><img src="docs/readme/flow-light.svg" alt="De la convocatoria a la justificación. Vigilar (las fuentes públicas, cada día), Leer el pliego (cada requisito con su cita literal y su página), Decidir (encaje, socios de solvencia, precio y caja), Firmar (una persona firma cada etapa, el modelo nunca), Ejecutar y justificar (cada obligación y cada euro, después de ganar)." width="100%"></picture>

Buscar y leer pliegos con IA ya es un producto común. bid-desk compite en los dos extremos. Cuando falta un requisito, propone socios que lo tienen. Después de ganar, sigue cada obligación del contrato y la justificación de cada euro.

## Úsalo en tu sector

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/adapt-dark.svg"><img src="docs/readme/adapt-light.svg" alt="Tu sector. Una carpeta con sus códigos, sus brechas típicas, su modelo de costes y sus reglas de gasto. El motor no cambia. Tus evidencias. Lo que tu empresa puede acreditar hoy. Cuando falta un requisito salen los socios que lo tienen. Tu caja. La tesorería disponible y lo que tarda en pagar cada administración, para saber si aguantas hasta el primer cobro. Tu herramienta de IA. El expediente es una carpeta y las skills son el procedimiento. Sirve con el asistente que ya use tu empresa." width="100%"></picture>

## Pruébalo

```bash
pip install -e ".[dev]"
python build.py              # reconstruye data/build.json y docs/index.html con la muestra
python -m pytest             # tests del motor
python -m evals.run          # evals del lector de pliegos, con un caso adversarial
```

*In English:* a business case and working MVP for an AI-assisted public tender desk. It covers what the market already does, and competes on two things the market leaves open. One is winning with a partner when you lack the solvency. The other is not losing money after you win, from the cash you need until the administration pays to every obligation and euro of the contract. It also ranks which sector to sell to first, from public award data.

## El detalle

<details><summary><b>Si tienes dos minutos</b></summary>

1. Abre **[El caso](https://ferdinandozcc.github.io/bid-desk/)**. Arriba están las cifras del mercado, en el centro el plan y la decisión, y abajo el despliegue con su criterio para parar.
2. Cambia el sector de arriba a **Limpieza** y abre **4 Precio**. Cada sector es una carpeta, como lo sería cada cliente. Aquí aparece un contrato que la empresa podría ganar, pero tendría que quedarse con los 14 trabajadores actuales y perdería 170.000 €.
3. Vuelve a **Formación** y abre **★ Socios de solvencia**. Cuando a la empresa le falta un requisito, salen las empresas que lo tienen y los contratos que lo prueban.
4. Abre **★ Caja y cobro**. El contrato lo paga una administración que tarda unos 53 días en pagar, así que hacen falta 54.054 € hasta el primer cobro y a la empresa le faltan 4.054 €. Con 28 administraciones distintas, el mismo contrato solo cabe en la caja con dos.
5. Vuelve a **El caso** y baja hasta **A qué sector venderle primero**. Los datos de adjudicaciones ponen primero a arquitectura e ingeniería, no a los sectores de ejemplo de la demo.

</details>

<details><summary><b>En una página</b></summary>

1. **El plan es usarlo en casa y venderlo fuera.** Primero sirve para las licitaciones propias. Después se vende como SaaS a empresas de otros sectores, y cada sector nuevo es una carpeta, no un producto nuevo.
2. **El mercado es grande y está poco disputado.** En España se publicaron 206.242 licitaciones en 2024, por 113.091 M€ sin impuestos, con una media de 2,94 licitadores.<sup>[1]</sup>
3. **El importe está muy concentrado.** El 0,2% de las 59.745 empresas adjudicatarias se llevó el 53% del importe en 2025.<sup>[2]</sup> Nuestra lectura es que, para una pyme, la barrera es la solvencia que se exige.
4. **Buscar y leer pliegos con IA ya es un producto común.** Hay herramientas desde 49 € al mes.<sup>[4]</sup> bid-desk cubre todo eso, pero no compite ahí.
5. **bid-desk compite en los dos extremos.** Cuando falta un requisito, propone socios que lo tienen, con los contratos que lo prueban. Después de ganar, sigue cada obligación del contrato, su evidencia, la penalidad que arriesga y la justificación de cada euro.
6. **Hay dos ideas extra, aparte del plan.** Una sirve a una empresa de formación, porque muchos pliegos de otros sectores exigen o puntúan formar al personal y esa formación se puede vender a quien se presenta. La otra es un radar de las administraciones donde casi nadie se presenta.
7. **La caja entra en la decisión (nuevo).** Una pyme que licita no suele caer por el margen, sino por la caja. bid-desk cruza cada pliego con lo que tarda en pagar su administración según Hacienda, y dice cuánta caja hace falta hasta el primer cobro.<sup>[13]</sup>
8. **A qué sector venderle primero, con datos (nuevo).** Arquitectura e ingeniería, y después servicios a empresas, por número de clientes posibles, fragmentación, tamaño de contrato y presión de precio. La tabla está en el apartado 3.
9. **El expediente es una carpeta (nuevo).** Cada licitación tiene una subcarpeta por etapa, del requisito a la justificación. La IA redacta dentro, con la herramienta que ya use la empresa, y una persona firma cada etapa antes de pasar a la siguiente. Es la disciplina de un expediente ante FUNDAE o el SEPE, aplicada a cualquier sector. El apartado 9 lo explica.
10. **Se despliega en tres fases, cada una con un criterio para parar.** La primera fase dura dos semanas, y su éxito o fracaso se mide con 10 pliegos reales.
11. **En uso propio, la herramienta se paga con poco (nuevo).** Basta con que ahorre unas 7 horas por pliego, de las 40 que suponemos que cuesta hoy. Con el ahorro supuesto, la mitad, el mismo equipo prepara 24 pliegos más al año.
12. **Como servicio, el precio lo decide todo (nuevo).** A 250 € al mes hacen falta 9 clientes de pago para cubrir media jornada de una persona. Al precio de la búsqueda en el mercado, 49 € al mes, harían falta más de 1.600. El apartado 6 da el detalle y los 16 supuestos.

</details>

<details><summary><b>6. Despliegue, con sus cifras y sus supuestos</b></summary>

```mermaid
gantt
  dateFormat YYYY-MM-DD
  title Aprender rápido, parar pronto
  section Fase 0 · PoC interno
  10 pliegos reales del propio sector     :a1, 2027-01-11, 14d
  section Fase 1 · MVP con 2 clientes de otro sector
  Carpeta nueva por cliente, socios con datos reales :a2, after a1, 28d
  section Fase 2 · Ejecución trazable de pago
  Contrato vivo, obligaciones y justificación :a3, after a2, 90d
```

| Fase | Pasa si | Se para si |
|---|---|---|
| 0. PoC interno, 2 semanas | 10 pliegos, 0 requisitos sin cita, la mitad del tiempo por pliego | Hay que corregir a mano más de 1 de cada 5 requisitos |
| 1. MVP, 4 semanas | Una carpeta nueva en menos de 2 días y al menos 1 UTE iniciada | Cada sector nuevo pide cambiar el motor |
| 2. De pago, 3 meses | 3 clientes de pago y 0 penalidades por obligaciones registradas | Los clientes solo usan la parte de búsqueda |

### Los números del plan

Cuánto tiene que pasar para que la herramienta se pague, en sus dos usos. Las cifras salen de [`bid/negocio.py`](bid/negocio.py) con los supuestos numerados de [`data/negocio.json`](data/negocio.json), y un test comprueba que las de este apartado coinciden con el código. Están redondeadas, porque vienen de supuestos.

**Antes de creer ninguna cifra, hay tres datos que la empresa ya conoce:** cuántas licitaciones prepara al año (S1), cuántas horas le lleva cada una (S2) y cuánto cuesta esa hora (S4). Son lo primero que hay que preguntar.

| Vista | Resultado | Qué lo decide |
|---|---|---|
| **Uso propio** | Se paga si ahorra **unas 7 horas por pliego**, de las 40 que suponemos. Con el ahorro supuesto, la mitad, deja **unos 8.400 € al año** en horas, unos 6.600 € el primer año contando la puesta en marcha | Pliegos al año (S1), horas por pliego (S2) y ahorro (S3) |
| **Servicio** | **9 clientes de pago** a 250 € al mes cubren media jornada de una persona. Cada cliente deja unos 200 € al mes, y captarlo y darlo de alta se recupera en unos 7 meses | Precio (S9), soporte por cliente (S11) y coste fijo (S13) |
| **Al precio del mercado** | A 49 € al mes, las 2 horas de soporte al mes casi se comen el precio. Harían falta **más de 1.600 clientes** | Por eso bid-desk no compite en la búsqueda |

- **Las horas ahorradas no son caja.** Lo son si el equipo las usa en algo que se cobra. Aquí se leen como capacidad: 24 pliegos más al año con el mismo equipo.
- **El coste del uso propio no incluye el sueldo de quien la lleve.** Ese puesto hace mucho más que esto. Sí incluye 80 horas de puesta en marcha, el mantenimiento y los créditos del modelo.
- **Un contrato ganado de más deja 13.400 € de margen.** El uso propio se pagaría con uno cada 3 o 4 años. No se suma al ahorro, porque no se puede medir hasta tener un año de licitaciones con la herramienta.
- **Moviendo un supuesto cada vez, el uso propio nunca pierde dinero.** El que más pesa es cuántos pliegos se preparan al año, de unos 3.100 € a unos 18.900 € de ahorro neto.
- **Si los tres supuestos de volumen salen bajos a la vez, pierde unos 800 € al año.** Por eso la fase 0 mide el tiempo por pliego antes de seguir.
- **El servicio depende sobre todo del precio y del soporte.** A 150 € al mes harían falta 17 clientes, y con 4 horas de soporte por cliente, 11.

**Un criterio que estaba mal.** Antes de hacer las cuentas, pusimos como meta de la fase 2 tener 3 clientes de pago. El punto muerto es 9. Tres clientes prueban que alguien paga, pero no pagan el producto. Ahora cada criterio se fija después de calcular qué necesita el plan. La meta de 3 clientes sigue en la fase 2, y un criterio nuevo pide llegar al punto muerto antes de terminar el primer año.

### Criterios con fecha

Los criterios de cada fase están en [`data/negocio.json`](data/negocio.json) con su fecha. El estado se calcula con la fecha de hoy. Si algo ya se cumple en la demo, se dice, pero no cuenta como medido.

| # | Fase | Qué se mide | Umbral | Vence |
|---|---|---|---|---|
| G1 | 0 | Requisitos sin cita literal en 10 pliegos reales | 0 | 25 ene 2027 |
| G2 | 0 | Tiempo por pliego frente al actual | la mitad o menos | 25 ene 2027 |
| G3 | 0 | Requisitos que hay que corregir a mano (para) | más de 1 de cada 5 | 25 ene 2027 |
| G4 | 1 | Carpeta de un cliente nuevo sin tocar el motor | menos de 2 días | 22 feb 2027 |
| G5 | 1 | UTE iniciada con un socio propuesto | al menos 1 | 22 feb 2027 |
| G6 | 1 | Clientes piloto que aceptan el precio | 1 de 2 | 22 feb 2027 |
| G7 | 2 | Clientes de pago | 3 | 23 may 2027 |
| G8 | 2 | Penalidades por obligaciones registradas | 0 | 23 may 2027 |
| G9 | Año 1 | Clientes de pago frente al punto muerto | 9 o más | 31 dic 2027 |

</details>

<details><summary><b>9. Carpetas y skills, o cómo se vende a otro sector</b></summary>

```
segments/
  formacion/   segmento.json · empresa/evidencias.json · empresa/aprendizajes.json · pliegos/ · ejecucion/ · expedientes/
  limpieza/    segmento.json · empresa/evidencias.json · pliegos/
  tic/         segmento.json · empresa/evidencias.json · pliegos/
  dependencia/ segmento.json · empresa/evidencias.json · pliegos/
.claude/skills/
  leer-pliego/ · matriz-cumplimiento/ · avanzar-expediente/ · justificacion-gasto/ · nuevo-sector/
```

- **Un sector o un cliente es una carpeta.** Lleva sus CPV, sus brechas típicas con coste y plazo, su modelo de costes, sus reglas de gasto y sus supuestos de caja. La tesorería disponible va en la carpeta de la empresa. El motor no cambia.
- **Las skills son el procedimiento.** Explican a un agente de IA cómo leer un pliego real, montar la matriz y revisar la justificación, siempre pasando por el control de citas.
- **El agente lee y redacta. Las cifras, los umbrales y las decisiones salen de código.**

### El expediente, etapa por etapa

```
segments/formacion/expedientes/FOR-2027-014/
  ESTADO.md            qué etapa está firmada, pendiente o bloqueada
  01-requisitos/       ETAPA.md · requisitos.md  · firma.json   firmada
  02-encaje/           ETAPA.md · matriz.md      · firma.json   firmada
  03-decision/         ETAPA.md · decision.md    · firma.json   firmada por dirección
  04-oferta/           ETAPA.md · oferta.md      · firma.json   firmada
  05-ejecucion/        ETAPA.md · obligaciones.md · firma.json  pendiente de firma
  06-justificacion/    ETAPA.md · firma.json                    bloqueada
```

- **Cada etapa dice qué lee, qué produce y quién la aprueba**, en su `ETAPA.md`. Cualquier herramienta de IA que abra la carpeta sabe qué hacer, sin depender de un producto concreto.
- **El motor escribe lo que produce cada etapa** con `python build.py`. La persona lo lee, y si está de acuerdo lo firma con `python -m bid.expediente firmar <carpeta de la etapa> "Nombre, cargo"`.
- **La firma guarda la huella del archivo leído.** Si el contenido cambia después, la firma deja de contar, la etapa se reabre y las siguientes se bloquean. Lo que se firmó es lo que se presentó.
- **La empresa aprende de cada licitación perdida.** Cada informe de adjudicación deja una lección en `empresa/aprendizajes.json`. Las etapas de encaje, decisión y oferta leen las suyas cuando el pliego trata ese punto, como la tutorización o la baja anormal.
- **El resultado es lo que vería un auditor.** Qué se leyó, qué se decidió, quién lo aprobó y cuándo, con la cita de cada requisito y cada obligación.

El expediente, las firmas, las personas y las lecciones son ficticios.

</details>

<details><summary><b>10. Ejecutarlo</b></summary>

```bash
pip install -e ".[dev]"
python build.py              # reconstruye data/build.json y docs/index.html con la muestra
BID_LIVE=1 python build.py   # feed real de la Plataforma y de la BDNS, si son accesibles
python -m pytest             # tests del motor
python -m evals.run          # evals del lector de pliegos, con un caso adversarial
```

La Action diaria [`watch.yml`](.github/workflows/watch.yml) lee las fuentes en vivo y deja el resultado en el resumen del job.\n\nLas imágenes de este archivo las dibuja `tools/readme_art.py` con las cifras del plan, y CI comprueba que están al día.

</details>

<details><summary><b>Términos</b></summary>

| Término | Qué es |
|---|---|
| Pliego | El documento con las reglas de una licitación: qué se pide, quién puede presentarse y cómo se puntúa |
| Solvencia | Lo que la empresa debe acreditar para poder presentarse, como facturación, contratos parecidos o certificados |
| UTE | Unión temporal de empresas, para presentarse juntas y sumar su solvencia |
| Subrogación | Obligación de quedarse con la plantilla que presta hoy el servicio |
| CPV | Código europeo que clasifica el objeto de cada contrato; sirve para filtrar por sector |
| Baja | Cuánto rebaja la oferta respecto al presupuesto. Una baja anormal hay que justificarla o la oferta queda fuera |
| DEUC | Declaración estándar europea con la que la empresa declara que cumple los requisitos |
| Certificación | El documento con el que la administración da por bueno el trabajo de un periodo, normalmente un mes, y que abre el plazo para pagarlo |
| PMP | Periodo medio de pago. Los días que tarda una administración en pagar a sus proveedores, publicado cada mes por Hacienda |
| Garantía definitiva | El 5% del precio que el adjudicatario deja depositado o avalado durante el contrato y el plazo de garantía |
| PLACSP y BDNS | La Plataforma de Contratación del Sector Público y la Base de Datos Nacional de Subvenciones, las dos fuentes públicas |

</details>

<details><summary><b>Fuentes</b></summary>

1. OIReScon, Informe Anual de Supervisión 2025, cifras de 2024: [resumen ejecutivo](https://www.hacienda.gob.es/rsc/oirescon/informe-anual-supervision-2025/ias2025-resumen-ejecutivo-es.pdf) y [conclusiones](https://www.hacienda.gob.es/rsc/oirescon/informe-anual-supervision-2025/ias2025-conclusiones-recomendaciones.pdf). Importe de 2024 citado en [El Periódico](https://www.elperiodico.digital/economia/alertas-licitaciones-publicas-pymes-licitacionix-533810.html).
2. Datos de Licitaciones.io citados en [Demócrata](https://www.democrata.es/economia/iberdrola-encabeza-la-contratacion-publica-en-espana-en-2025-con-6-629-millones-adjudicados/).
3. OIReScon, [Infocifras del cuarto trimestre de 2025](https://www.hacienda.gob.es/rsc/oirescon/infocifras/infocifras-4t-2025.pdf), citado en [AlertaLicita](https://alertalicita.com/es/ano-2025-licitaciones-en-cifras/).
4. [LicitaIA](https://licitaia.org/buscar), planes y precios.
5. FUNDAE, [Balance de situación 2024](https://www.fundae.es/docs/default-source/publicaciones-y-evaluaciones/informes-y-balances/balance-de-situación-2024-(1).pdf).
6. [LICAI, de Eivor Systems](https://eivor.es/en/digital-solutions/licai/).
7. [Licitra](https://licitra.es/).
8. [SOPHIA](https://www.sophia-anphis.es/).
9. Cobrief, ficha en [SourceForge](https://sourceforge.net/software/product/Deepbloo/).
10. [Tech.eu sobre Altura](https://tech.eu/2025/06/09/altura-raises-eur8m-for-ai-powered-bid-management-platform/).
11. Datos abiertos: [licitaciones de la Plataforma de Contratación](https://www.hacienda.gob.es/es-ES/GobiernoAbierto/Datos%20Abiertos/Paginas/licitaciones_plataforma_contratacion.aspx) y [Base de Datos Nacional de Subvenciones](https://datos.gob.es/es/catalogo/e05250001-base-de-datos-nacional-de-subvenciones).

12. [LicitaPilot, mercado por sector](https://licitapilot.com/mercado), agregados de la Plataforma de Contratación por división CPV, consultado el 10 de diciembre de 2026.
13. Ministerio de Hacienda, [periodo medio de pago a proveedores de agosto de 2026](https://www.hacienda.gob.es/en-gb/prensa/noticias/paginas/2026/20261022-np-pmp-agosto.aspx), nota de prensa del 22 de octubre de 2026. El plazo legal, 30 días para aprobar cada certificación y 30 para pagarla, está en el artículo 198.4 de la Ley 9/2017.

*Las empresas, los pliegos, los importes y las adjudicaciones de la demo son ficticios. Los plazos de pago de las administraciones y los datos de sectores son reales. Las fuentes en vivo son públicas.*

</details>

El problema con datos, el mercado, dónde competimos, cómo decide la herramienta, las apuestas, los riesgos y lo que funciona hoy están en [DETALLE.md](DETALLE.md), apartados 1 a 5, 7 y 8.
