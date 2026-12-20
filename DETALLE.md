# bid-desk, la versión larga

El [README](README.md) es la versión corta. Aquí están los apartados del caso de negocio que no caben en una portada. Las fuentes numeradas están al final del README.

## 1. El problema, con datos

| Dato | Valor | Qué significa |
|---|---|---|
| Licitaciones publicadas en 2024 | 206.242, por 113.091 M€<sup>[1]</sup> | Hay volumen de sobra en casi cualquier sector |
| Importe licitado en 2025 | 143.921,76 M€, un 27,81% más que en 2024<sup>[3]</sup> | El mercado crece |
| Licitadores por procedimiento | Media de 2,94 y mediana de 2<sup>[1]</sup> | Presentarse bien ya es media victoria |
| Concentración | El 0,2% de las empresas se lleva el 53% del importe<sup>[2]</sup> | La pyme pierde por solvencia y por capacidad de preparar ofertas |
| Plazo de pago de las comunidades autónomas, agosto de 2026 | 27,05 días de media, de 17,50 en Aragón a 53,42 en Illes Balears<sup>[13]</sup> | Ganar no basta. Hay que financiar el contrato hasta el primer cobro, y eso depende de quién paga |
| Crédito de formación usado por las empresas en 2024 | 644,6 M€, el 53% del asignado<sup>[5]</sup> | Unos 572 M€ quedaron sin usar *(estimación propia)*. Es una oportunidad aparte para una empresa de formación, en la sección 5 |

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
