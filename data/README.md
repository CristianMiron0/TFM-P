# Datos de Pallete

Los datos no se versionan: se descargan o se generan. Solo están en el repositorio las reglas del equipo: `data/bedca/` y `data/reglas/`.

## Preparar los datos para SQL

Desde la raíz del repositorio, con las dependencias instaladas:

```bash
python -m pallete.descargar                    # AESAN, CIQUAL y las dos fuentes de recetas
python -m pallete.descargar open_food_facts    # opcional: unos 1,6 GB
python -m pallete.silver                       # genera data/silver/
python -m pallete.base_datos                   # los carga en PostgreSQL y crea gold
```

BEDCA se genera con su cuaderno, porque necesita la copia autorizada del equipo (ver [Alimentos BEDCA](#alimentos-bedca)).

| Fichero en `data/silver/` | Una fila es | Clave | Filas |
|---|---|---|---:|
| `aesan_productos.csv` | un producto vendido en España en 2022 | `ean` | 29.573 |
| `off_productos.csv` | un producto de Open Food Facts asociado a España | `ean` | 344.582 |
| `ciqual_alimentos.csv` | un alimento genérico de CIQUAL | `codigo` | 3.185 |
| `recetas.csv` | una receta | `receta_id` (`url` también es única) | 12.412 |
| `receta_lineas.csv` | una línea de ingredientes de una receta | `receta_id` + `linea` | 74.782 |
| `bedca_alimentos.csv` | un alimento genérico | `bedca_id` | 969 |

Los recuentos son de las descargas del 22/12/2026. Open Food Facts cambia a diario, así que el suyo variará. El de BEDCA es el esperado: el paso nuevo se ha probado con datos ficticios, pero falta ejecutarlo con la copia del equipo.

Formato común: UTF-8, separador `;`, nutrientes por 100 g o 100 ml. Una casilla vacía significa «no lo sabemos», nunca cero. En particular, `alergenos` vacío **no** significa que el producto no lleve alérgenos.

`receta_id` se asigna por orden del fichero original. Es estable mientras no cambie ese fichero; para enlazar con otras fuentes se usa `url`.

### Reglas del equipo

Son ficheros CSV que se editan a mano. Al cambiarlos, hay que repetir la carga.

| Fichero en `data/reglas/` | Contenido |
|---|---|
| `alimentos.csv` | 333 alimentos genéricos: grupo, peso de una pieza, de un envase típico y de una taza (solo si no son los 200 g generales), alérgenos típicos, de qué alimento toma la mediana, su código en CIQUAL y sinónimos separados por una barra vertical |
| `categorias.csv` | A qué grupo pertenece cada sección de la tienda, para los productos sin alimento. Columnas: sección, palabras que hacen cambiar la regla (expresión regular; vacía si vale para toda la sección) y grupo (vacío si con esas palabras no se puede saber) |
| `unidades.csv` | 30 unidades de cocina, su peso aproximado y sus abreviaturas |
| `alergenos.csv` | Los 14 alérgenos de declaración obligatoria y cómo los escribe Open Food Facts |

Los pesos son estimaciones nuestras, pendientes de revisión.

### Base de datos

La base no se incluye en el repositorio: se recrea con el último comando de arriba. Las tablas finales están en el esquema `gold`, descritas en [docs/modelo_datos.md](../docs/modelo_datos.md). Cómo arrancar PostgreSQL está en el [README](../README.md#base-de-datos).

Los cuadernos describen la limpieza de la actividad 1 y generan sus propios ficheros. Lo que alimenta SQL es la tabla anterior. El motivo está en [docs/decisiones.md](../docs/decisiones.md).

## AESAN - DATOS PARA LA CESTA DE LA COMPRA 
## Fuente

- Organismo: Agencia Española de Seguridad Alimentaria y Nutrición (AESAN).
- Recurso: Excel de composición de alimentos y bebidas comercializados en España en 2022.
- Página de descarga: https://www.aesan.gob.es/va/datos-abiertos/alimentos-y-bebidas
- Método de obtención: descarga manual desde Datos abiertos → Alimentos y bebidas.
- Fecha de descarga: 03/12/2026.
- Original conservado: `data/bronze/alimentos.xlsx`, que es el que lee el cuaderno. Todas las rutas escritas como `data/...` parten de la raíz de Pallete.
- Hoja: `DATOS`
- Columnas: 19.
- Registros: **29.573** antes de aplicar filtros. Hemos comparado la hoja `DATOS` del [Excel publicado por AESAN](https://www.aesan.gob.es/va/dam/jcr:5f9691b8-10dc-4c23-9963-9b4e829308eb/BasedatosWeb.xlsx) con la del archivo usado en el cuaderno (`data/bronze/alimentos.xlsx`). Al leer ambas con `header=1`, coinciden las 19 columnas y todos sus valores, en el mismo orden. El recuento excluye el título y los encabezados.

## Cobertura y limitaciones

La base recoge productos comercializados en España con información recopilada durante 2022. AESAN indica que los datos fueron recogidos por terceros y que pueden haber cambiado posteriormente. La exactitud de la información declarada en el etiquetado corresponde al operador económico.

Esta fuente describe productos comercializados; no debe confundirse con una tabla de alimentos genéricos como BEDCA.

**Frecuencia:** conocemos el año de recogida (2022), pero no hemos confirmado cada cuánto se recogen nuevos datos, cuándo se actualiza el Excel ni cuánto tiempo pasa hasta su publicación. Sirve como primera muestra para la cesta, no como inventario actual de una tienda.

**Privacidad:** las columnas describen productos, marcas e ingredientes; no recogen las compras ni los hábitos de personas usuarias de Pallete. El EAN del original identifica un producto, no a una persona. Para repetir esta actividad no se necesitan cuentas de clientes, historiales de compra ni credenciales.

## Condiciones de reutilización

El [aviso legal de AESAN](https://www.aesan.gob.es/aviso-legal) permite, salvo indicación expresa en contrario, reproducir total o parcialmente, modificar, distribuir y comunicar la información para usos comerciales y no comerciales. Esto cubre el análisis académico, la limpieza y la publicación de muestras bajo esas condiciones. Hay que citar la fuente, mencionar la fecha de última actualización del documento y no desnaturalizar su contenido. El CSV limpio es una transformación de Pallete, no una publicación oficial de AESAN.

La fecha de descarga y el año de los datos no son la fecha de última actualización del Excel. Esta última no está confirmada aquí. Para compartir una copia, comprueba la fecha y si el recurso tiene condiciones particulares; mientras tanto, se puede facilitar el enlace oficial y los pasos siguientes.

## Cómo reproducir la tabla limpia

1. Desde la página de AESAN enlazada arriba, descarga el Excel de composición de alimentos y bebidas comercializados en España en 2022. Guárdalo sin modificar como `data/bronze/alimentos.xlsx`. Si ya tienes la muestra documentada, utiliza esa: no hace falta volver a descargarla.
2. Abre la carpeta **Pallete** en VS Code con soporte para Jupyter. En el entorno de Python que usarás para el cuaderno, instala las dependencias. Esta actividad se ejecutó con Python 3.13.9 y estas versiones:

   ```bash
   python -m pip install pandas==3.1.2 openpyxl==3.1.5 matplotlib==3.11.2 ipykernel==7.4.0
   ```

3. Abre el [cuaderno de Python](../notebooks/Alimentos_cesta-1.ipynb), selecciona ese entorno como kernel y pulsa **Ejecutar todo**. Las primeras celdas cargan el Excel. Las de «Limpieza en silver» seleccionan las columnas, aplican las reglas y guardan el resultado. Las últimas vuelven a leer el CSV para comprobarlo.
4. Con la muestra documentada se obtienen **27.813 filas y 12 columnas** en `data/silver/alimentos_silver.csv`, en UTF-8 y con punto y coma como separador. Cada ejecución vuelve a generar ese CSV. Para conservar una salida anterior, ejecuta el cuaderno en otra copia del proyecto con la misma estructura. El Excel original se conserva.

## Qué contiene el CSV

Cada fila es una ficha para la cesta. El nombre comercial, la marca y la denominación legal ayudan a reconocer el producto; la lista de ingredientes describe qué lleva. Si falta un texto, la casilla queda vacía.

Las otras ocho columnas son energía en kJ, energía en kcal, grasa total, grasas saturadas, hidratos de carbono, azúcares, proteínas y sal. Los seis últimos valores se expresan en gramos. Las cantidades se refieren a **100 g o 100 ml** según la etiqueta, no al envase completo. No se descarta un producto por declarar cero: solo se exige que los ocho datos estén presentes.

La marca está informada en las 27.813 fichas. Para la cesta, se interpreta junto con el nombre comercial y la denominación legal: ocho referencias con denominación «LECHUGA ICEBERG» declaran tres perfiles nutricionales distintos. No se eliminan por compartir variedad ni se promedian sus etiquetas. La comprobación de duplicados exactos compara las 12 columnas, incluida la marca.

La [entrega de la actividad](../docs/entregas/01_python.md) explica qué cambió entre el Excel y la tabla limpia.

## COMMUNITY RECIPE DATASET - RECETAS

## Fuente

- **Autores:** Alexander Almendral y Pau Ortí.
- **Institución:** Universitat Oberta de Catalunya.
- **Recurso:** Community Recipe Dataset.
- **Página de descarga:** https://zenodo.org/records/4681803
- **Método de obtención:** descarga manual del archivo CSV desde el repositorio Zenodo.
- **Formato:** CSV.
- **Fecha de descarga:** 06/12/2026.
- **Archivo original conservado:** `data/bronze/recipes.csv`.
- **Registros:** 12.641 recetas.
- **Columnas:** 7.

## Cobertura y limitaciones

El dataset contiene 12.641 recetas en español recopiladas de la plataforma RecetasGratis. Cada registro incluye información identificativa de la receta, su autor, categoría, subcategoría, ingredientes, elaboración y enlace a la fuente original.

**Frecuencia:** el dataset corresponde a una versión publicada el 12 de abril de 2021 (versión v1). No se ha confirmado una frecuencia de actualización ni un calendario de nuevas publicaciones. Por tanto, debe tratarse como una recopilación estática y no como un catálogo actualizado de recetas.

**Limitaciones:** no incluye información nutricional estructurada, cantidades normalizadas de ingredientes ni información sobre el número de raciones. Los ingredientes y las instrucciones de elaboración se encuentran en campos de texto, por lo que sería necesario procesarlos posteriormente para obtener información nutricional.
## Condiciones de uso

El conjunto de datos está publicado bajo la licencia **Creative Commons Attribution 4.0 International (CC BY 4.0)**.

Esta licencia permite compartir y adaptar los datos, incluso con fines comerciales, siempre que se cumplan las condiciones de atribución.

En particular, se debe:
- Reconocer la autoría de Alexander Almendral y Pau Ortí.
- Incluir una referencia a la licencia CC BY 4.0.
- Indicar si se han realizado modificaciones sobre los datos originales.
- No imponer restricciones adicionales que limiten los usos permitidos por la licencia.

Por tanto, la licencia permite utilizar y transformar el dataset para el desarrollo de Pallete, manteniendo el reconocimiento de la fuente original.

## Protección y privacidad

El conjunto de datos contiene información sobre recetas: títulos, autores, categorías, ingredientes, instrucciones de elaboración y enlaces a las fuentes originales.

No contiene información sobre compradores, consumidores ni hábitos alimentarios individuales.

La variable `Recipe_author` identifica a los autores asociados a las recetas y puede incluir nombres de personas. Esta información debe tratarse de acuerdo con las condiciones aplicables a los datos personales, evitando utilizarla si no resulta necesaria para el funcionamiento de Pallete.

Para el análisis nutricional de las recetas, las variables relevantes son principalmente los ingredientes y la información de elaboración. No es necesario conservar la identidad de los autores para este objetivo.

El archivo original se conserva en la capa Bronze y las transformaciones se realizan sobre una copia de trabajo, manteniendo separada la fuente original de los datos procesados.

## Granularidad y variables

La unidad de observación es la receta: cada fila representa una receta individual.

El conjunto de datos contiene siete variables:

| Variable | Descripción |
|---|---|
| `Dish_Title` | Título o nombre de la receta. |
| `Recipe_author` | Autor asociado a la receta. |
| `Recipe_category` | Categoría de la receta. |
| `Recipe_subcategory` | Subcategoría de la receta. |
| `Recipe_ingredients` | Lista de ingredientes de la receta. |
| `Recipe` | Instrucciones de elaboración de la receta, organizadas por pasos. |
| `Source` | Enlace a la página original de la receta. |

Las variables de ingredientes y elaboración son las más relevantes para Pallete, ya que permiten identificar los alimentos que componen cada preparación.

Sin embargo, el dataset no proporciona de forma estructurada las cantidades normalizadas de cada ingrediente ni la información nutricional de las recetas. Para calcular la composición nutricional será necesario procesar los ingredientes y relacionarlos con otras fuentes de información nutricional.

La granularidad es compatible con el análisis a nivel de receta, pero será necesario revisar la estructura de los ingredientes para determinar hasta qué punto pueden identificarse y relacionarse de forma fiable con otras fuentes.


## RECETASDELAABUEL@ - TIEMPO Y COMENSALES

- **Recurso:** [RecetasDeLaAbuel@](https://huggingface.co/datasets/somosnlp/RecetasDeLaAbuela), creado en el Hackathon SomosNLP de 2024.
- **Fichero:** `recetasdelaabuela.csv` (20.085 filas y 19 columnas), guardado en `data/bronze/`. **Fecha de descarga:** 22/12/2026.
- **Para qué se usa:** aporta duración, comensales y los ingredientes separados en una lista. Nuestra fuente principal no tiene esos datos.
- **Cómo se une:** las dos proceden de recetasgratis.net y se unen por la dirección web. Coinciden 8.867 de 12.412 recetas, y 6.386 tienen tiempo y comensales.
- **Por qué no `main.csv`:** ese fichero del mismo recurso perdió minutos. Por ejemplo, «1h 30m» aparece como «01:00».
- **Cobertura:** muy desigual. Solo 1 de las 1.256 recetas de «Aves y caza» tiene tiempo, y en «Pan y bollería» lo tiene un 3 %.
- **Condiciones de uso, pendientes de aclarar:** la ficha indica la licencia «openrail» sin explicar qué permite, y los datos se obtuvieron por *web scraping*. Hasta consultarlo con el profesorado, no se redistribuyen ni el original ni las tablas derivadas.
- **Privacidad:** no se utilizan datos de autores.

## OPEN FOOD FACTS
## Fuente

- **Autor:** Stéphane Gigandet.
- **Entidad gestora:** Open Food Facts (asociación sin ánimo de lucro / association loi 1901 con sede en Francia).
- **Recurso:** Open Food Facts Dataset.
- **Página de descarga:** http://world.pro.openfoodfacts.org/data
- **Método de obtención:** descarga manual del archivo CSV "Food" desde el apartado CSV Data Export.
- **Formato:** csv.gz.
- **Fecha de descarga:** 19/11/2026.
- **Archivo original conservado:** `/data/bronze/en.openfoodfacts.org.products.csv.gz`.
- **Registros:** entre 3.5 a 4 millones el global / 363,524 para España.
- **Columnas:** 211.

## Cobertura y Limitaciones

La base recoge productos alimentarios comercializados a nivel global, construidos de forma colaborativa (crowdsourcing) por personas usuarias y fabricantes mediante el escaneo de códigos de barras y fotografías del etiquetado.

Al tratarse de una fuente abierta sin auditoría previa obligatoria, la completitud de los campos (valores nutricionales, ingredientes o alérgenos) es desigual y puede contener errores tipográficos, duplicados o registros desactualizados si un fabricante ha reformulado el producto.

**Frecuencia:** la plataforma se actualiza de forma continua en tiempo real (y genera volcados diarios), pero nuestro análisis parte de un volcado estático descargado en noviembre de 2026. Sirve como catálogo de referencia nutricional y de etiquetas para el motor de recomendaciones, no como inventario vivo ni garantía de disponibilidad actual en un supermercado concreto.

## Condiciones de uso

Los datos de Open Food Facts se distribuyen bajo licencias abiertas: la estructura y base de datos se rigen por la Open Database License (ODbL v1.0 - https://opendatacommons.org/licenses/odbl/1-0/ ), los contenidos individuales por la Database Contents License (DbCL v1.0 - https://opendatacommons.org/licenses/dbcl/1-0/ ) y las fotografías de productos por la licencia Creative Commons Atribucion ShareAlike (CC BY-SA - https://creativecommons.org/licenses/by-sa/3.0/deed.en).

 Estas licencias permiten el acceso, uso, modificación y reutilización incluso con fines comerciales, siempre que se respete la atribución a la fuente y, en caso de publicar bases de datos derivadas o combinadas, se mantengan condiciones abiertas equivalentes (share-alike) e indicando los cambios realizados.

 Como condiciones prácticas de reutilización y buenas prácticas técnicas, es obligatorio citar a Open Food Facts como fuente (enlazando a su sitio web o recurso correspondiente) y respetar las normas de uso de la plataforma:
  - no se permite incorporar datos copiados de otras webs o bases de datos de terceros sin permiso.
  - si en algún momento se consulta su API o servicios en línea hay que identificar las peticiones con un User-Agent propio y respetar los límites de peticiones (rate limits).

  ## Proteccion y privacidad

Privacidad: las columnas describen productos, marcas, ingredientes e información nutricional; no recogen las compras ni los hábitos de personas usuarias de Pallete. El código de barras (EAN/GTIN) identifica un artículo comercial, no a una persona.

El archivo original se conserva en la capa Bronze y las transformaciones se realizan sobre una copia posteriormente catalogada como Silver, manteniendo separada la fuente original de los datos procesados.

## Reproduccion y obtencion del Dataset

Desde la pagina de data de Open Food Fact (http://world.pro.openfoodfacts.org/data) hay que dirigirse al apartado **CSV Data Export** y seleccionar el link que se situa en **Food**

El archivo descargado ya se encuentra en formato .csv.gz. Tan solo será necesario colocarlo en la carpeta data/bronze sin hacer ninguna modificación adicional. No es necesario tener la extension .gz para operar.

Las librerias necesarias se encuentrarn en el requeriments.txt. Una vez instaladas tan solo se ha de ejecutar en orden el Nootebook **openFoodFacts.ipynb** ubicado en la carpeta **notebooks**

## CIQUAL - NUTRICIÓN DE ALIMENTOS GENÉRICOS

- **Fuente:** ANSES (Agencia nacional francesa de seguridad sanitaria). *CIQUAL food composition table 2020*. [doi.org/10.5281/zenodo.4770202](https://doi.org/10.5281/zenodo.4770202).
- **Licencia:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Permite usar y adaptar los datos citando la fuente e indicando los cambios.
- **Obtención:** `python -m pallete.descargar ciqual`. El original queda en `data/bronze/ciqual_2020.xls`.
- **Contenido:** 3.185 alimentos con sus nutrientes por 100 g, en inglés.

Cambios que hace [silver_ciqual.py](../src/pallete/silver_ciqual.py):

| En el original | En silver |
|---|---|
| Coma decimal | Punto decimal |
| `-` | Vacío: no se sabe |
| `traces` o `< 0,5` | 0: hay tan poco que el laboratorio no lo pudo medir |
| Falta la energía, pero no los componentes | Se calcula y se marca en `energia_calculada` (784 alimentos) |
| Grasa 0 sin dato de saturadas, o hidratos 0 sin dato de azúcares | 0: no puede haber |
| El código 9621 repetido, la segunda vez vacío | Se quita la fila vacía |

## Alimentos BEDCA

El [cuaderno](../notebooks/alimentos_bedca.ipynb) reproduce la selección de la actividad. Usa datos de composición de alimentos, sin identificadores personales. Son fotos de versiones concretas de España, Estados Unidos y Chequia: la equivalencia de preparación, formulación, unidad y componente debe verificarse por alimento; no se ha confirmado una periodicidad común de actualización.

1. Desde la raíz del repositorio, instala las dependencias de `requirements.txt` en el entorno de Jupyter.
2. Coloca estas tres entradas en `data/bronze/bedca/` (carpeta local no versionada):

   | Nombre local | Obtención y versión | SHA-256 de la muestra usada |
   |---|---|---|
   | `Palette_BEDCA_CSV_y_XML_originales.zip` | Instantánea del equipo de [BEDCA](https://www.bedca.net/bdpub/), con `alimentos.csv` y `valores.csv` en la raíz y XML de origen. Solicitar acceso a la copia autorizada del equipo para repetir la entrega exacta. | `da9dc64284799ba2698b4efd57c4e3e2ecbce2f72fefb3a047c4f84a1935525c` |
   | `USDA_SR_Legacy_2018.zip` | Descargar el [CSV oficial SR Legacy 04/2018](https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip) y renombrar el ZIP sin extraerlo. | `b80817294b8850530aaedf2e515c02593b1824f763a0ff356e5c2081643e6fd0` |
   | `NutriDatabaze-v11.26.csv` | Obtener la [exportación oficial v11.26](https://www.nutridatabaze.cz/en/download-data/) con registro y renombrar el CSV sin volverlo a guardar en Excel. | `e4e8feb79a1b8a7d2dfaf8b23022c8bb81e2f7cd6b476fdf7e912a16f8e6df99` |

3. Ejecuta `notebooks/alimentos_bedca.ipynb` desde el principio. Usa `preparar_tabla_bedca.py` y los registros de revisión en `data/bedca/`: `candidatos.csv` vincula identificadores de alimentos y componentes (no contiene los valores de las bases externas); `decisiones_azucares.csv` recoge las 90 decisiones y sus motivos. Son las correspondencias de esta versión, no un algoritmo que apruebe automáticamente nuevos alimentos. El cuaderno recupera los valores desde las tres entradas, reconstruye las etapas en memoria y escribe `data/silver/bedca/palette_por_100g_final_sin_nulos.csv` (UTF-8 con BOM, separador `;`).

La salida conserva el ID BEDCA, el nombre y ocho valores por 100 g de porción comestible: energía en kJ y kcal; grasa total, saturadas, hidratos, azúcares, proteínas y sal en g. La primera exploración del cuaderno reproduce el subconjunto de energía de la prueba; el resto usa la extracción completa. El script `notebooks/bedca_desde_origen.py` documenta la consulta directa original. Una nueva consulta no garantiza la misma muestra ni sustituye al ZIP de la entrega.

**Distribución:** BEDCA indica derechos reservados. NutriDatabaze exige registro y remite a sus condiciones de licencia. No se ha acreditado permiso de redistribución de las exportaciones o de la tabla derivada; se mantienen en local, también las salidas ejecutadas del cuaderno. La tabla puede revisarse con acceso autorizado a la muestra. Si no puede facilitarse al profesorado, acordar una vía de revisión antes de entregar.
