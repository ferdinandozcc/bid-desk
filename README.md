# bid-desk

**Licitaciones y subvenciones con agentes, carpetas y skills.** Encuentra las oportunidades, lee las reglas citando cada frase, dice si encajan, calcula la oferta, comprueba que la caja aguanta hasta el primer cobro y, después de ganar, sigue cada obligación y cada euro.

[![bid-desk en ocho pantallas: el caso, vigilar, leer el pliego, socios de solvencia, precio, ejecución, gasto y formación dentro de otras licitaciones](docs/hero.gif)](https://ferdinandozcc.github.io/bid-desk/)

**[Abrir la demo](https://ferdinandozcc.github.io/bid-desk/)** · funciona en el móvil, sin instalar nada · las empresas, pliegos e importes de la demo son ficticios, y un proceso diario lee las fuentes públicas reales

**El plan.** Una empresa usa bid-desk primero en sus propias licitaciones y después lo vende como servicio (SaaS) a empresas de otros sectores que también licitan. Cada sector es una carpeta con sus reglas, así que venderlo a uno nuevo no obliga a rehacer el producto.

Este repositorio es un caso de negocio con su prueba de concepto. Reúne datos, mercado, apuestas, árbol de decisión, riesgos y un producto que funciona.

## Si tienes dos minutos

1. Abre **[El caso](https://ferdinandozcc.github.io/bid-desk/)**. Arriba están las cifras del mercado, en el centro el plan y la decisión, y abajo el despliegue con su criterio para parar.
2. Cambia el sector de arriba a **Limpieza** y abre **4 Precio**. Cada sector es una carpeta, como lo sería cada cliente. Aquí aparece un contrato que la empresa podría ganar, pero tendría que quedarse con los 14 trabajadores actuales y perdería 170.000 €.
3. Vuelve a **Formación** y abre **★ Socios de solvencia**. Cuando a la empresa le falta un requisito, salen las empresas que lo tienen y los contratos que lo prueban.
4. Abre **★ Caja y cobro**. El contrato lo paga una administración que tarda unos 53 días en pagar, así que hacen falta 54.054 € hasta el primer cobro y a la empresa le faltan 4.054 €. Con 28 administraciones distintas, el mismo contrato solo cabe en la caja con dos.
5. Vuelve a **El caso** y baja hasta **A qué sector venderle primero**. Los datos de adjudicaciones ponen primero a arquitectura e ingeniería, no a los sectores de ejemplo de la demo.

*In English:* a business case and working MVP for an AI-assisted public tender desk. It covers what the market already does, and competes on two things the market leaves open. One is winning with a partner when you lack the solvency. The other is not losing money after you win, from the cash you need until the administration pays to every obligation and euro of the contract. It also ranks which sector to sell to first, from public award data.

---

## En una página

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

---

## 1. El problema, con datos

| Dato | Valor | Qué significa |
|---|---|---|
| Licitaciones publicadas en 2024 | 206.242, por 113.091 M€<sup>[1]</sup> | Hay volumen de sobra en casi cualquier sector |
| Importe licitado en 2025 | 143.921,76 M€, un 27,81% más que en 2024<sup>[3]</sup> | El mercado crece |
| Licitadores por procedimiento | Media de 2,94 y mediana de 2<sup>[1]</sup> | Presentarse bien ya es media victoria |
| Concentración | El 0,2% de las empresas se lleva el 53% del importe<sup>[2]</sup> | La pyme pierde por solvencia y por capacidad de preparar ofertas |
| Plazo de pago de las comunidades autónomas, agosto de 2026 | 27,05 días de media, de 17,50 en Aragón a 53,42 en Illes Balears<sup>[13]</sup> | Ganar no basta. Hay que financiar el contrato hasta el primer cobro, y eso depende de quién paga |
| Crédito de formación usado por las empresas en 2024 | 644,6 M€, el 53% del asignado<sup>[5]</sup> | Unos 572 M€ quedaron sin usar *(estimación propia)*. Es una oportunidad aparte para una empresa de formación, en la sección 5 |

---

## 2. Qué hace ya el mercado

| Herramienta | Qué ofrece | Señal |
|---|---|---|
| LicitaIA | Análisis de pliegos con IA, DEUC y oferta técnica<sup>[4]</sup> | Plan Pro a 49 €/mes |
| LICAI (Eivor) | Búsqueda en más de 140 fuentes, análisis de pliegos y documentación completa de la oferta<sup>[6]</sup> | Se presenta como líder en España |
| Licitra | Alertas por CPV y territorio, análisis competitivo y baja recomendada<sup>[7]</sup> | Pymes de sectores técnicos |
| SOPHIA | Encaje por IA a partir de la descripción de la empresa<sup>[8]</sup> | España |
| Cobrief | Requisitos, plazos y criterios con cada afirmación enlazada a su fuente<sup>[9]</sup> | Nórdicos y Europa |
| Altura | Agentes de IA autónomos para preparar ofertas, 8 M€ en Serie A<sup>[10]</sup> | Europa, bien financiada |

**Conclusión.** Lo que se repite en todos es buscar, leer, citar, decidir y redactar. Eso es lo mínimo exigible. bid-desk lo cubre entero (sección 8) y no basa en ello su diferencia.

---

## 3. Dónde competimos

```mermaid
flowchart LR
  A[Vigilar] --> B[Leer el pliego] --> C[Encaje y go/no-go] --> D[Precio y memoria] --> E[Presentar] --> F[Ejecutar] --> G[Justificar]
  C -. falta solvencia .-> S[★ Socios de solvencia]
  F --> O[★ Obligaciones y penalidades]
  G --> T[★ Trazabilidad del gasto]
  B -. pliegos de otros sectores .-> X[★ Formación dentro de otras licitaciones]
  A -. adjudicaciones .-> R[★ Radar de poca competencia]
  C -. quién paga y cuándo .-> K[★ Caja y cobro]
  classDef dif fill:#fff6dd,stroke:#f2c14e,color:#5c4300;
  class S,O,T,X,R,K dif;
```

| | Qué es | Por qué gana |
|---|---|---|
| **★ Socios de solvencia** | Cuando falta un requisito de solvencia, busca en las adjudicaciones públicas quién lo cumple y con qué contratos lo prueba | El resto de herramientas se quedan en el no. Cada cliente nuevo es un socio posible para los demás, así que el producto mejora con cada alta |
| **★ Ejecución trazable** | Cada cláusula se convierte en una obligación con su evidencia, su frecuencia y la penalidad que arriesga. Cada gasto se liga a una partida y a un requisito | Es la parte que nadie automatiza y la que más dinero hace perder. Una empresa que lleva años justificando formación ante FUNDAE y el SEPE ya domina esta disciplina |
| **★ Caja y cobro** | Cruza cada pliego con el plazo medio de pago real de su administración, que publica Hacienda cada mes, y calcula la caja necesaria hasta el primer cobro, lo que cuesta financiarla y el aval de la garantía. Compara el mismo contrato con 28 administraciones | Las herramientas del mercado se paran en la adjudicación. Ganar un contrato que no se puede financiar es peor que perderlo, y ese riesgo se ve antes de presentar |
| **★ Formación dentro de otras licitaciones** *(idea extra, para una empresa de formación)* | Detecta en pliegos de limpieza, software u obras la formación que se puntúa o se exige | Convierte cada licitación de otro sector en un cliente posible para una empresa de formación, con la necesidad y el plazo ya definidos |
| **★ Radar de poca competencia** *(idea extra)* | Ordena las administraciones que contratan según cuántas ofertas reciben de media | Con una mediana de 2 licitadores, elegir dónde competir pesa tanto como cómo hacerlo |

### A qué sector venderle primero

Las adjudicaciones públicas por sector dicen dónde empezar a vender, sin depender de intuiciones.<sup>[12]</sup> El cálculo está en [`bid/sectores.py`](bid/sectores.py) y los datos, con su fuente, en [`data/sectores.json`](data/sectores.json).

| # | Sector | Empresas que ganan (35) | Cinco mayores (20) | Contrato medio (25) | Baja mediana (20) | Puntuación |
|---|---|---|---|---|---|---|
| 1 | Arquitectura e ingeniería (CPV 71) | 13.892 | 7% | 194 mil € | 15% | **3,65** |
| 2 | Servicios a empresas (CPV 79) | 16.384 | 11,9% | 162 mil € | 4,7% | **3,15** |
| 3 | Servicios recreativos, culturales y deportivos (CPV 92) | 15.740 | 10,6% | 67 mil € | 0% | **2,51** |
| 4 | Reparación y mantenimiento (CPV 50) | 11.636 | 20,7% | 401 mil € | 1,8% | **2,46** |
| 5 | Limpieza, residuos y medio ambiente (CPV 90) | 6.418 | 35,3% | 535 mil € | 10,5% | **1,98** |
| 6 | Sanidad y servicios sociales (CPV 85) | 7.472 | 26,2% | 367 mil € | 1,3% | **1,42** |
| 7 | Tecnologías de la información (CPV 72) | 6.494 | 30,7% | 331 mil € | 3,8% | **1,16** |
| 8 | Hostelería y restauración (CPV 55) | 9.625 | 36,2% | 89 mil € | 0% | **0,62** |

**Primero, arquitectura e ingeniería.** 13.892 empresas distintas han ganado contratos, las cinco mayores solo se llevan el 7% del importe y la baja mediana es del 15%. Hay muchos clientes posibles, ninguno con un departamento de licitaciones que nos haga la competencia, y el precio aprieta, que es donde más ayudan el escandallo y la caja. **Después, servicios a empresas.** Mover cualquier peso 10 puntos arriba o abajo no cambia el primero.

Entre paréntesis, el peso de cada criterio, que es un supuesto. Cada criterio se escala de 0 a 5 entre los sectores de la tabla. Limpieza y TIC son los ejemplos de la demo, no los primeros por datos. Las cifras son históricas acumuladas, no de un solo año. El sector de formación es el propio, así que no compite en esta tabla.

---

## 4. Cómo decide la herramienta

```mermaid
flowchart TD
  P[Pliego nuevo] --> Q{¿Cada requisito tiene cita literal?}
  Q -- no --> X[Se rechaza el requisito]
  Q -- sí --> S{¿Cumplimos la solvencia?}
  S -- sí --> E{¿Coste mínimo por debajo del presupuesto?}
  S -- no --> T{¿Se cierra la brecha antes del plazo?}
  T -- sí --> C[Go con condiciones: coste y responsable]
  T -- no --> U{¿Hay un socio que la tenga?}
  U -- sí --> V[Go en UTE o integrando su solvencia]
  U -- no --> N[No-go registrado con su motivo]
  C --> E
  V --> E
  E -- no --> N2[No-go: ganar sería perder dinero]
  E -- sí --> B{¿Se puede bajar tanto como la baja media histórica?}
  B -- sí --> K{¿La caja aguanta hasta el primer cobro?}
  B -- no --> GT[Go solo por la parte técnica]
  K -- sí --> M{¿Financiar el cobro se come el margen?}
  K -- no --> KC[Go con condiciones: financiación pactada antes de presentar]
  M -- no --> G[Go]
  M -- sí --> N3[No-go: cobrar tarde se come el margen]
```

Las tres decisiones de la demo salen de este árbol.
- **Formación:** go con condiciones, porque falta un contrato similar y hay cinco socios posibles. Además, hay que cubrir 4.054 € de caja hasta el primer cobro, porque la Comunidad Autónoma de Canarias paga a unos 23 días y se cobra a unos 53.
- **Limpieza:** no-go. Falta la ISO 14001 y no da tiempo a conseguirla. Además, la subrogación de 14 trabajadores hace que el coste mínimo supere en 170.000 € el presupuesto.
- **Software:** go solo si se gana por la calidad técnica. Sin perder dinero el precio solo puede bajar un 5,5%, y las ofertas del sector bajan de media un 14,8%. Además, cobrar a 56 días se come el 20% del margen.

---

## 5. Apuestas e hipótesis

Cada apuesta tiene una forma barata de probarla y un criterio para pararla.

| Apuesta | Hipótesis | Cómo se prueba | Sigue si | Se para si |
|---|---|---|---|---|
| **El plan: SaaS para otros sectores** | Empresas de otro sector pagan por la herramienta si les ahorra tiempo y errores en sus licitaciones | 2 clientes piloto de otro sector, cada uno con su carpeta | 1 de los 2 paga después del piloto | Ninguno la usa más allá de la búsqueda |
| ★ Socios de solvencia | Las pymes aceptan ir en UTE si se les da el socio con pruebas | Ofrecerlo en 5 no-go reales del propio sector | 1 UTE iniciada en 4 semanas | Nadie contacta a ningún socio propuesto |
| ★ Ejecución trazable | Una empresa paga por no perder penalidades y justificar sin sustos | 1 contrato vivo con su registro de obligaciones | 0 penalidades por obligaciones registradas en 3 meses | El registro no se actualiza sin que alguien lo persiga |
| ★ Formación en otras licitaciones *(idea extra)* | Quien licita en otro sector compra la formación que el pliego pide | Contactar a los adjudicatarios de 10 pliegos con formación obligatoria | 2 propuestas aceptadas | Ningún adjudicatario lo ve como un problema que pagar |
| ★ Radar de poca competencia *(idea extra)* | Licitar donde compiten pocos sube la tasa de éxito | Comparar la tasa de éxito en órganos señalados y en el resto durante un trimestre | Más éxito en los señalados | Sin diferencia |
| ★ Caja y cobro | Una pyme cambia a qué licita, o cómo lo financia, cuando ve la caja que necesita antes de presentar | Revisar con 3 clientes sus últimos 10 pliegos con el pagador y la caja calculados | En 2 de los 3 la caja cambia al menos una decisión | Ninguna decisión cambia |
| Crédito de formación sin usar *(sin construir)* | Las empresas con crédito sin usar responden a un aviso con su importe estimado | Una página que estima el crédito con los datos públicos de la empresa | Un 5% de contactos pide propuesta | Menos del 1% |
| Financiación de contratos *(dimensionada en ★ Caja y cobro, sin acuerdos aún)* | Un contrato con ejecución trazable consigue avales y anticipos más baratos | Hablar con 3 entidades financieras con el registro de un contrato real | Una entidad ofrece mejores condiciones | Ninguna valora la trazabilidad |
| Encaje semántico con embeddings *(sin construir)* | Encuentra más licitaciones útiles que el CPV y las palabras clave | Comparar con la versión actual sobre un mes de feed real | Un 20% más de licitaciones relevantes | Menos de un 5% |

---

## 6. Despliegue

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

---

## 7. Dependencias y riesgos

| Riesgo o dependencia | Impacto | Mitigación |
|---|---|---|
| Los pliegos reales llegan en PDF escaneado y con formatos muy distintos | Alto | Un agente lee el PDF, y el mismo control de citas rechaza lo que no esté en el texto |
| La API de la BDNS y el feed de la Plataforma cambian o se caen | Medio | Los dos se leen sin depender de su versión, y la página se construye igual con la última muestra |
| Las reglas legales son más finas que las del PoC (integración de solvencia, baja anormal, topes de gasto) | Alto | Cada regla está en la carpeta del sector, a la vista, y la validación jurídica es parte de la fase 0 |
| Los supuestos de precio están mal calibrados | Medio | Se calibran con las adjudicaciones del sector y se muestran como supuestos, nunca como datos |
| Un socio propuesto es competidor directo | Medio | El socio es una sugerencia; el acuerdo siempre es humano |
| El plazo de pago de un órgano concreto difiere de la media de su administración | Medio | La media de Hacienda es la primera aproximación, y se sustituye por el historial real de cobros del cliente en cuanto lo hay |
| Los datos por sector vienen de un agregador privado | Medio | Se contrastan con las tablas de la OIReScon y, en vivo, se calculan desde las adjudicaciones de la Plataforma |
| Datos de clientes y alumnado | Alto | Nada personal sale hacia un modelo; las evidencias se guardan en la carpeta del cliente |

---

## 8. Qué funciona hoy

| Paso | Qué hace | Dónde | Estado |
|---|---|---|---|
| Vigilar | Feed de la Plataforma por CPV y por afinidad con la descripción; convocatorias de la BDNS por palabras clave | [`bid/watch.py`](bid/watch.py) | Funciona con muestra; en vivo desde la Action |
| Leer el pliego | Requisitos, criterios, presupuesto, plazo, garantía, pago, subrogación, obligaciones y penalidades, cada uno con su cita | [`bid/pliego.py`](bid/pliego.py) | Funciona; control de citas en CI |
| Lectura con agente | Un modelo propone los requisitos y el código decide cuáles acepta | [`bid/agent.py`](bid/agent.py) | Opcional, necesita clave |
| Evals del lector | El control de citas acepta una lectura fiel y rechaza una cifra cambiada, un valor que no corresponde, una página equivocada y un requisito inventado | [`evals/`](evals) | En CI; en vivo con la Action [`evals-live.yml`](.github/workflows/evals-live.yml) |
| Encaje | Matriz de cumplimiento, brechas con días y coste, y go, go con condiciones o no-go | [`bid/matrix.py`](bid/matrix.py) | Funciona |
| ★ Socios | Empresas que cubren la brecha, con los contratos que lo prueban | [`bid/market.py`](bid/market.py) | Funciona con muestra |
| ★ Radar | Ofertas recibidas y baja media por órgano | [`bid/market.py`](bid/market.py) | Funciona con muestra |
| Precio | Escandallo, precio mínimo, puntos por baja, umbral de baja anormal calibrado con adjudicaciones | [`bid/offer.py`](bid/offer.py), [`bid/execution.py`](bid/execution.py) | Funciona |
| Memoria | Índice por criterio con páginas en proporción a sus puntos | [`bid/offer.py`](bid/offer.py) | Funciona |
| Presentar | Borrador del DEUC con lo acreditado y control formal antes de presentar | [`bid/execution.py`](bid/execution.py) | Funciona |
| ★ Ejecución | Registro de obligaciones con evidencias, vencimientos y exposición a penalidades | [`bid/execution.py`](bid/execution.py) | Funciona |
| ★ Gasto | Cada gasto contra partidas, periodo, documentos, requisito y topes | [`bid/ledger.py`](bid/ledger.py) | Funciona |
| ★ Formación en otras licitaciones | Formación puntuable u obligatoria en pliegos de otros sectores, con las horas | [`bid/execution.py`](bid/execution.py) | Funciona |
| ★ Caja y cobro | Pagador citado del pliego, días hasta cobrar con el plazo medio de pago real, caja hasta el primer cobro, coste de financiarla y del aval, y el mismo contrato con 28 administraciones | [`bid/caja.py`](bid/caja.py), [`data/pmp.json`](data/pmp.json) | Funciona con datos reales de agosto de 2026 |
| ★ Alumnos que terminan | Tasa de finalización prevista por acción formativa contra la que exige el contrato, alumnos en riesgo y a quién llamar esta semana | [`bid/finalizacion.py`](bid/finalizacion.py) | Funciona con asistencia ficticia |
| ★ Formación pagada con FUNDAE | La formación que exige un contrato de otro sector, con el crédito de formación del adjudicatario que la paga y el ingreso para la empresa de formación | [`bid/fundae.py`](bid/fundae.py), [`data/fundae.json`](data/fundae.json) | Funciona con reglas reales y supuestos del adjudicatario |
| ★ Acreditar a la plantilla | Cuando el pliego exige personal con certificado, quién puede acreditar su experiencia con el procedimiento oficial y si así se cierra la brecha | [`bid/acredita.py`](bid/acredita.py), [`data/acredita.json`](data/acredita.json) | Funciona con requisitos reales y plantilla ficticia |
| Expediente en carpetas | Una subcarpeta por etapa con lo que lee, lo que produce y quién la aprueba. La firma guarda la huella de lo firmado, y una etapa sin firma bloquea las siguientes | [`bid/expediente.py`](bid/expediente.py), [`segments/formacion/expedientes/`](segments/formacion/expedientes/FOR-2027-014) | Funciona con firmas ficticias |
| Aprendizajes | Lo que enseñó cada licitación perdida, que las etapas de encaje, decisión y oferta leen si el pliego trata ese punto | [`segments/formacion/empresa/aprendizajes.json`](segments/formacion/empresa/aprendizajes.json) | Funciona con lecciones ficticias |
| Los números del plan | Dos vistas, uso propio y servicio, con 16 supuestos numerados, sensibilidad, punto muerto y criterios con fecha | [`bid/negocio.py`](bid/negocio.py), [`data/negocio.json`](data/negocio.json) | Funciona; las cifras del README se comprueban en un test |
| A qué sector vender | Ranking de sectores con datos de adjudicaciones, pesos a la vista y prueba de sensibilidad | [`bid/sectores.py`](bid/sectores.py), [`data/sectores.json`](data/sectores.json) | Funciona |

Tres de estos pasos (leer el pliego, comprobar el encaje y revisar la justificación) también existen como agentes evaluados en la biblioteca [Agents](https://github.com/ferdinandozcc/Agents), cada uno con un caso adversarial.

---

## 9. Carpetas y skills, o cómo se vende a otro sector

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

---

## 10. Ejecutarlo

```bash
pip install -e ".[dev]"
python build.py              # reconstruye data/build.json y docs/index.html con la muestra
BID_LIVE=1 python build.py   # feed real de la Plataforma y de la BDNS, si son accesibles
python -m pytest             # tests del motor
python -m evals.run          # evals del lector de pliegos, con un caso adversarial
```

La Action diaria [`watch.yml`](.github/workflows/watch.yml) lee las fuentes en vivo y deja el resultado en el resumen del job.

---

## Términos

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

---

## Fuentes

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
