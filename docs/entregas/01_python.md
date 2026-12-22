# Actividad 1 · Datos para la cesta de Palette

## ¿Para qué usamos los datos de AESAN?

En Palette queremos que una persona pueda reconocer los productos que añade a su cesta y consultar su información nutricional. Para probarlo, usamos el Excel de AESAN sobre alimentos y bebidas comercializados en España en 2022. Cada fila describe un producto comercial. Las recetas y sus instrucciones vendrán de otra fuente.

## ¿Qué obtuvimos después de la limpieza?

Partimos de **29.573 filas y 19 columnas**. Para la cesta elegimos 12 columnas: cuatro describen el producto (nombre comercial, marca, denominación legal y lista de ingredientes) y ocho recogen sus datos nutricionales.

| Paso | Resultado |
|---|---:|
| Filas del Excel antes de aplicar filtros | 29.573 |
| Filas descartadas porque faltaba algún dato nutricional | 1.654 |
| Fichas indistinguibles en las 12 columnas de la cesta, retiradas después del filtro | 106 |
| **Fichas finales para la cesta** | **27.813** |

Conservamos los ceros: que una etiqueta indique **0 g de sal** no es lo mismo que tener la casilla vacía. También convertimos a número el valor `5,8` de grasas saturadas y quitamos los espacios sobrantes al principio y al final de los textos antes de comparar filas.

## Qué hemos aprendido sobre la cesta de la compra

Las 27.813 fichas tienen marca y ocho valores nutricionales numéricos finitos. No hay filas idénticas en esas 12 columnas. El EAN del original no forma parte del CSV: las 106 repeticiones retiradas no prueban que hubiera 106 productos erróneos en AESAN.

**Ejemplo de elección por marca.** Hay una sola ficha cuya denominación legal es exactamente «LECHUGA», ocho con «LECHUGA ICEBERG» y dos con «LECHUGA ROMANA». Las denominaciones que añaden «TROCEADA» se cuentan aparte. Las ocho iceberg declaran tres perfiles nutricionales: se conservan para que la información corresponda al producto que se compra. El nombre comercial también importa: `CONSUM LECHUGA ICEBERG` se declara legalmente como `ENSALADA` y no está entre esas ocho. Una coincidencia en la lista de ingredientes tampoco identifica el alimento: las cifras de un sándwich con lechuga corresponden al sándwich entero.

Para Palette, lo importante es que la persona pueda reconocer el producto que quiere añadir a su cesta. Las **448 fichas sin nombre comercial** tienen una denominación legal que podemos mostrar. Por eso decidimos conservarlas.

Exigir los ocho datos nutricionales completos también tiene un coste. De las **2.383 entradas del grupo de frutas, hortalizas y legumbres**, solo **931** pasaron ese filtro antes de quitar duplicados. Si una persona no encuentra una hortaliza en Palette, puede que estuviera en el Excel original y que le faltara algún dato nutricional.

También vimos que una ficha completa puede contener cifras que conviene revisar. En **18 fichas** aparecen más grasas saturadas que grasa total y en **26**, más azúcares que hidratos de carbono. Conservamos esos valores: sin contrastarlos con la etiqueta no sabemos qué cifra habría que corregir.

## ¿Nos sirven estos datos para Palette?

**Sí. Aunque los datos se recogieron en 2022, nos sirven para probar una primera versión de la cesta de la compra.** Con las 27.813 fichas podemos mostrar productos reconocibles y la información nutricional que declaraban entonces. No podemos asegurar que todos sigan a la venta o que su composición sea la misma hoy. Para calcular los nutrientes de una compra, además, necesitamos saber cuánto se ha comprado y si la etiqueta toma como referencia **100 g o 100 ml**.

## Cómo encaja esta fuente en el proyecto

De partida, queremos distinguir cuatro conjuntos de datos:

| Conjunto de datos | ¿Para qué lo queremos? |
|---|---|
| Productos para la cesta de la compra | Para elegir el producto que se compra. Un bote de garbanzos puede reconocerse por el nombre, la marca y la descripción de la etiqueta. Aquí usamos AESAN. |
| Alimentos para cocinar | Para reconocer los ingredientes tal como los usamos en casa. Una receta puede pedir «garbanzos cocidos» sin indicar una marca ni un envase concreto. |
| Recetas | Para saber qué platos podemos sugerir, qué ingredientes y cantidades hacen falta, qué le falta a la persona y cómo se prepara el plato. |
| Consejos nutricionales | Para ofrecer explicaciones breves y basadas en fuentes fiables, con un tono cercano y sin juzgar lo que la persona compra o cocina. |

En esta actividad hemos trabajado con datos reales para **la cesta**. Los otros tres conjuntos forman parte del diseño del proyecto y todavía no los hemos incorporado.

**Si mantener dos listados de alimentos complica demasiado el proyecto, usaremos un único catálogo tanto para la cesta como para cocinar.** Por ejemplo, la persona podrá añadir «garbanzos cocidos» a la cesta y Palette utilizará esa misma entrada para comprobar si los tiene al preparar una receta. En ese caso daremos prioridad a reconocer el alimento frente a distinguir todas sus presentaciones comerciales. Las recetas y los consejos seguirán teniendo sus propios conjuntos de datos.

**Archivos del proyecto:** [cuaderno de Python con el análisis y las comprobaciones](../../notebooks/Alimentos_cesta-1.ipynb) · tabla limpia que genera el cuaderno: `data/silver/alimentos_silver.csv` · [origen y descarga de los datos](../../data/README.md).

## Análisis de la fuente de recetas

### ¿Para qué usamos los datos de recetas?

Palette necesita identificar los ingredientes de las recetas para poder relacionarlos con la información nutricional de los alimentos. Para explorar esta funcionalidad, utilizamos Community Recipe Dataset, una recopilación de recetas en español procedentes de RecetasGratis.

### ¿Qué obtuvimos después del análisis y la limpieza?

Partimos de **12.641 registros y 7 columnas**.

| Comprobación | Resultado |
|---|---:|
| Registros originales | 12.641 |
| Registros sin ingredientes ni instrucciones | 228 |
| Registro adicional sin ingredientes | 1 |
| Registros excluidos | 229 |
| **Registros finales en Silver** | **12.412** |

Conservamos las siete columnas originales. Los registros sin autor se mantienen porque esta información no es imprescindible para el análisis nutricional.

Los títulos repetidos no se consideran duplicados: corresponden a recetas con contenidos diferentes. Tampoco se encontraron filas completamente duplicadas.

### ¿Qué hemos aprendido sobre los datos?

El dataset contiene información sobre títulos, autores, categorías, subcategorías, ingredientes, instrucciones y fuentes originales.

Detectamos que **4.972 registros no tienen autor**, pero esto no impide utilizar sus ingredientes e instrucciones.

También encontramos 229 registros sin información sobre ingredientes. Se excluyeron porque no permiten identificar los alimentos que componen la receta. Entre ellos hay contenidos de tipo artículo que no corresponden a una receta individual.

### ¿Nos sirven estos datos para Palette?

La fuente permite disponer de un catálogo inicial de recetas en español y explorar la relación entre platos e ingredientes.

Sin embargo, tiene limitaciones importantes: los ingredientes aparecen en texto libre, no hay cantidades normalizadas ni información nutricional estructurada. Por tanto, será necesario procesar los ingredientes y relacionarlos con una base de composición nutricional para poder calcular los nutrientes de cada receta.

### Archivos del proyecto

- Dataset original: `data/bronze/recipes.csv`.
- Dataset limpio: `data/silver/recipes_silver.csv`.
- Cuaderno de análisis y limpieza: `notebooks/recetas_cesta.ipynb`.
- Origen y condiciones de uso: `data/README.md`.

Para reproducir el proceso de limpieza y generar el archivo Silver, ejecutar el cuaderno notebooks/recetas_cesta.ipynb desde la carpeta raíz del proyecto.

## Análisis de OpenFoodFacts

### Para que usamos los datos?

Open Food Facts es una BBDD con un gran volumen de datos de alimentos que se rellena principalmente por usuarios de todo el mundo, tras investigar es una de las BBBDD mas interesantes que se usan para proyectos alimenticios y de nutricion, dispone de muchos datos utiles, para nuestro caso en concreto, contamos con alimentos y sus valores de proteinas y Kcal.

Open Food Facts es ademas de uso libre y perfectamente brindado para usos academicos, siempre y cuando se haga mencion a la fuente original y se mantenga la integridad de los datos.

### ¿Qué obtuvimos después del análisis y la limpieza?

Iniciamos con una Tabla de enormes proporciones con 211 columnas y que abarcaba registros recopilados de practicamente todo el mundo. Tras la limpieza hemos sido capaces de reducir drasticamente el numero de columnas utiles así como filtrar los registros para alimentos de España ademas de limpieza de registros invalidos.

| Comprobación | Resultado |
|---|---:|
| Columnas originales | 211 |
| Columnas finales |21 |
| Registros Iniciales ESP | 363,524 |
| Registros finales | 245,129 |

Se realizaron varios analisis para los duplicados. Debido al gran numero de columnas era necesario ir comprovando por pasos si realmente los valores que se duplicaban tenian sentido o se estaban generando (o bien ignorando por el sistema) debido a columnas que aportaban diferentes valores no coherentes.

A medida que reduciamos y filtrabamos los datos podiamos analizar los duplicados de manera mas precisa, de esta manera hemos podido ir afinando la precision de los datos a un estado muchisimo mas tratable para nuestro porducto.

### ¿Nos sirven estos datos para Palette?

Lo mas importante para empezar son los datos de proteinas y Kcal por cada producto, hemos hecho incapié en que el dataset final cuente 100% con estos datos. Adicionalmente esta BBDD nos ofrece datos adicionales practicos para un entorno de nutrición que podrian resultarnos de utilidad, no para mostrarlos al cliente pero quizas para filtros internos así como otras opciones que se puedan implementar en Palette. 

Adicionalmente nos hemos centrado en los productos que estan disponibles en España lo que creemos que es mas apropiado para poder trabajar adecuadamente.

Ahora bien, todos los datos nos seran utiles? Open Food Facts no deja de ser una BBDD comunitaria por lo que será necesario utilizar los datos con cabeza y entendiendo siempre el contenido que estamos usando así como tener en cuenta si podemos permitirnos que ciertas columnas puedan estar vacias ya que es lo comun en una BBBDD de este tipo.

### Archivos del proyecto

- Dataset original: `data/bronze/en.openfoodfacts.org.products.csv.gz`.
- Dataset limpio: `data/silver/openfoodfacts_spain_silver.tsv.gz`.
- Cuaderno de análisis y limpieza: `notebooks/openFoodFacts.ipynb`.
- Origen y condiciones de uso: `data/README.md`.


## Alimentos BEDCA

**Pregunta:** ¿qué alimentos del catálogo tienen los ocho valores necesarios para consultar un perfil nutricional completo en Palette? Cada ficha distingue el alimento y, cuando se conoce, su preparación. No se combinaron alimentos crudos y cocidos ni se cruzó esta muestra con las compras de personas usuarias.

| Etapa | Resultado |
|---|---|
| Catálogo y prueba de energía | 969 alimentos; 955 con energía, 14 sin registro. |
| Tabla por 100 g comestibles | Ocho columnas, energía publicada o convertida con 4,184 kJ/kcal; sal equivalente a partir del sodio (g × 2,5). Se ajusta la base por kilogramo cuando corresponde. |
| Revisión USDA y NutriDatabaze | 1.196 vacíos y 401 ceros en las ocho columnas. Se revisaron 90 candidatos de azúcares: solo 5 se incorporaron; la cobertura pasó de 180 a 185 alimentos. En caso de duda se conservó el dato anterior. |
| Coherencia | Cuatro alertas parte–total. Se corrigieron las saturadas del chayote según USDA 170402. Las demás quedaron documentadas sin sustitución. |
| Salida | 142 alimentos con los ocho campos informados; 827 excluidos de esta selección. Se admiten ceros; el redondeo a dos decimales se aplica después del filtro. |

**Limitación:** la selección favorece a los alimentos mejor documentados, especialmente en azúcares: un ingrediente excluido no tiene por qué carecer de ese nutriente. Completo no significa validado: persiste en la muestra la alerta de champiñones en conserva (azúcares superiores a los hidratos declarados).

[Cuaderno y validaciones](../../notebooks/alimentos_bedca.ipynb) · [Entradas y reproducción](../../data/README.md#alimentos-bedca)

## Revisión posterior, antes de SQL (22/12/2026)

Lo anterior describe la entrega original y se conserva como evidencia. Al preparar SQL vimos que aquellas tablas no se podían relacionar entre sí, y generamos una nueva versión de silver con `python -m pallete.silver`:

| Fuente | Problema para SQL | Cambio | Antes | Ahora |
|---|---|---|---:|---:|
| AESAN | Sin código de barras ni categoría. Al exigir los ocho nutrientes, frutas, hortalizas y legumbres pasaban de 2.383 a 931. | Se conservan código, categoría y todos los productos. | 27.813 | 29.573 |
| Open Food Facts | Sin marca, azúcares ni hidratos. Los códigos perdían los ceros iniciales. | Se eligen las columnas por nombre y se valida el código. | 245.129 | 344.582 |
| Recetas | Sin tiempo ni comensales. Los ingredientes estaban pegados en un solo texto. | Se unen con una segunda fuente y se retira el autor. | 12.412 | 12.412 |
| BEDCA | Solo 142 alimentos para reconocer ingredientes. | El cuaderno guarda también el catálogo completo. | 142 | 969 (pendiente de ejecutar) |

Con el código recuperado, **25.916 de los 29.573 productos de AESAN (88 %) aparecen también en Open Food Facts**. De ellos, 8.121 declaran alérgenos.

De las 364.600 filas de España en Open Food Facts se descartan 20.006 con un código de barras no válido (en la muestra revisada, sobre todo códigos internos o de peso) y 12 repetidas. También se vacían 422 valores imposibles, como más de 100 g de un nutriente en 100 g de producto.
