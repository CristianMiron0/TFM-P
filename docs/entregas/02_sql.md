# Actividad 2 · SQL: modelo de datos y capa gold

## Objetivo

Reunir productos, recetas y alimentos en una base de datos que responda a lo que hará Pallete: partir de una cesta, proponer recetas que se puedan cocinar a tiempo, decir qué falta y calcular cantidades y nutrición por persona.

El problema, la persona usuaria y la primera versión están en [proyecto.md](../proyecto.md). El motivo de cada decisión, en [decisiones.md](../decisiones.md).

## Qué entra y qué sale

| Capa | Dónde | Contenido |
|---|---|---|
| Silver | `data/silver/*.csv` → esquema `silver` | Una tabla por fuente, ya limpia |
| Reglas del equipo | `data/reglas/*.csv` → esquema `silver` | 333 alimentos, 30 unidades y 14 alérgenos, con sus sinónimos, y el grupo de 65 secciones de la tienda |
| Modelo | esquema `modelo` | Entidades relacionadas con claves |
| Gold | esquema `gold` | `producto`, `receta` y `receta_ingrediente`, además de `validacion` y `cobertura` |

El diagrama, las relaciones y el diccionario están en [modelo_datos.md](../modelo_datos.md).

## Cómo se construye

| Orden | Fichero | Qué hace |
|---|---|---|
| 1 | [01_crear_tablas.sql](../../sql/01_crear_tablas.sql) | Borra y crea los esquemas, con claves y restricciones |
| 2 | [base_datos.py](../../src/pallete/base_datos.py) | Copia los CSV en `silver` |
| 3 | [02_generar_modelo.sql](../../sql/02_generar_modelo.sql) | Une las fuentes de productos y lee cada línea de receta |
| 4 | [03_generar_gold.sql](../../sql/03_generar_gold.sql) | Calcula las tablas finales |
| 5 | [04_validar_gold.sql](../../sql/04_validar_gold.sql) | Comprueba el resultado y mide la cobertura |
| 6 | [05_consultas_ejemplo.sql](../../sql/05_consultas_ejemplo.sql) | Responde a los usos de la web |

Los pasos 1 a 5 se ejecutan con `python -m pallete.base_datos` (unos 20 segundos). Python solo carga ficheros y coordina; todas las transformaciones están en SQL.

**Repetir no duplica.** Cada ejecución reconstruye todo dentro de una transacción: o termina bien entera, o la base se queda como estaba. Se ha ejecutado dos veces seguidas y las tres tablas gold salieron idénticas.

## Las dos uniones importantes

### Productos de AESAN con Open Food Facts

Se unen por código de barras, uno a uno como máximo, porque es clave primaria en las dos tablas. Se usa `LEFT JOIN`: un producto sin pareja no se pierde.

| | Filas |
|---|---:|
| Productos antes de unir | 29.573 |
| Productos después | 29.573 |
| Con pareja en Open Food Facts | 25.916 (87,6 %) |
| Sin pareja: se conservan sin alérgenos ni Nutri-Score | 3.657 |

El código solo se usa aquí, por dentro. Nadie tendrá que escribirlo ni escanearlo, y sin Open Food Facts el resto del proceso funciona igual.

### Recetas con productos

No comparten ningún código, así que se unen a través de un **alimento genérico**. «2 cebollas medianas» y una bolsa de cebollas de la tienda apuntan los dos al alimento `cebolla`.

Cada línea se lee en tres pasos. Por ejemplo, «1½ cucharadas soperas de aceite de oliva»:

1. **Cantidad:** 1,5.
2. **Unidad:** cucharada, unos 12 g.
3. **Alimento:** `aceite de oliva`. Resultado: 18 g.

Para comparar nombres se quitan acentos, plurales y adjetivos como «picada» o «mediana», y después se exige que coincidan enteros. Se eligió así porque un error de este tipo puede ocultar un alérgeno: es preferible dejar una línea sin reconocer que relacionarla mal.

| | Filas |
|---|---:|
| Líneas en silver | 74.782 |
| Títulos retirados («Para el relleno») | 165 |
| Líneas en gold | 74.617 |
| Con alimento reconocido | 62.176 (83,3 %) |
| Con alimento y gramos | 50.821 (68,1 %) |

Las no reconocidas se conservan con su texto, para que la persona pueda leerlas.

Los gramos salen del primer dato disponible, del más fiable al menos:

1. **El peso escrito entre paréntesis.** «1 lata de tomate (500 gr)» son 500 g. Si dice «300 gr cada una», se multiplica por las latas.
2. **La unidad.** Una cucharada son 12 g. Una taza son 200 g, salvo en seis alimentos ligeros o densos: una de harina son 140 g, según 95 líneas de receta que dan las dos medidas.
3. **El peso de una pieza o de un envase típico** de ese alimento: una cebolla, 150 g; una lata de leche condensada, 380 g.

Si el envase no tiene un tamaño habitual, o hay más de cuatro («15 paquetes de galletas»), la línea se queda sin gramos.

### De qué grupo es cada producto

El grupo (verdura, lácteo, pescado…) sirve para medir la variedad de una cesta. Se decide en este orden:

1. **El de su alimento**, si se conoce. «MUSCLOS EN ESCABETX» es `mejillón en conserva`: marisco.
2. **El de su sección en la tienda**, si no. Un yogur de limón no es ingrediente de ninguna receta, pero está en «Yogures»: lácteo.
3. **Ninguno**, ante la duda. Un yogur de soja o un cóctel de frutos secos y maíz se quedan vacíos.

| | Productos | % |
|---|---:|---:|
| Grupo de su alimento | 7.321 | 24,8 |
| Grupo de su sección | 14.261 | 48,2 |
| Sin grupo: sobre todo platos preparados, postres, aperitivos y bebidas | 7.991 | 27,0 |

La columna `origen_grupo` guarda cuál de los dos se usó. Un grupo de sección no sirve para unir con recetas, porque «lácteo» no dice si es leche o queso.

**Revisión a mano.** Se leyeron 200 productos con grupo elegidos al azar. El grupo era incorrecto o dudoso en dos: una gamba que la propia fuente describe como hamburguesa y una banderilla con boquerón clasificada como verdura. También apareció un bote de garbanzos cocidos tomado por secos. Eran 42 legumbres en ese caso y se corrigieron con una regla.

El alimento se busca primero en la denominación legal, porque el nombre comercial engaña más: «CAMPOFRIO LECHE» son salchichas. Por eso no se usa cuando contradice a la sección, ni en platos preparados ni en alternativas vegetales.

## De dónde sale la nutrición de una receta

Cada alimento toma su nutrición de una sola fuente:

| Fuente | Alimentos | Cuándo |
|---|---:|---|
| CIQUAL 2020, la tabla francesa de composición de alimentos | 142 | Frescos y básicos: fruta, verdura, pescado, harina, vino |
| Mediana de productos de AESAN | 99 | Elaborados y alimentos sin un equivalente claro en CIQUAL |
| Mediana de productos de Open Food Facts | 62 | Igual, si AESAN tiene pocos productos |
| Sin dato | 30 | Casi todos, especias y hierbas, que no cuentan en el cálculo |

**Por qué CIQUAL.** Es una tabla oficial de la agencia francesa ANSES, con licencia abierta (CC BY 4.0). Una etiqueta describe un producto y CIQUAL describe el alimento: con etiquetas, el plátano salía a 122 kcal, porque algunos productos llamados «plátano» son aperitivos, y con CIQUAL sale a 90. En lo demás coinciden bastante, lo que da confianza en las dos: zanahoria, 34 y 40; huevo, 141 y 140; arroz, 346 y 352.

**Cómo se une.** El equipo eligió a mano el código de cada alimento, en la columna `codigo_ciqual` de `data/reglas/alimentos.csv`. No se une por nombre porque CIQUAL está en inglés y distingue, por ejemplo, la patata cruda de la cocida.

**Energía calculada.** A muchos alimentos frescos les falta la energía, pero no sus componentes. Se calcula con los factores del Reglamento (UE) 1169/2011: 9 kcal por gramo de grasa, 7 de alcohol, 4 de hidratos o proteínas, 3 de ácidos orgánicos y 2 de fibra. Se comprobó con los 2.297 alimentos que tienen las dos cosas: en el 97 % la diferencia no llega al 5 %.

La mediana es el valor central, y un producto mal etiquetado apenas la mueve. Se revisaron todas, y se descartaron las que no eran creíbles. Por ejemplo, «sandía» daba 97 kcal porque muchos productos con ese nombre son golosinas.

La nutrición por ración solo aparece si se cumplen tres condiciones, provisionales hasta la actividad 3:

- Se ha podido calcular al menos el 80 % de los ingredientes, sin contar agua, sal, especias y hierbas.
- Los ingredientes sin nutrición no pesan más del 20 % del total. Sin esta regla, una carne con tomate cuya carne no se reconoce mostraba 111 kcal: las del tomate. Afecta a 225 recetas, que ahora se quedan sin dato.
- No pasa de 2.000 kcal por ración. Suelen ser masas o salsas cuya ficha indica «1 comensal».

**Comprobación a mano.** «Compota de manzana y plátano», para una persona: una manzana de 180 g a 53,8 kcal son 97, y un plátano de 120 g a 90,5 kcal son 109. Suman 205 kcal con decimales, lo mismo que guarda `gold.receta`.

## Controles de calidad

Las 19 comprobaciones cuentan filas incorrectas. Lo esperado es 0 en todas, y es lo obtenido. Si una falla, la carga se detiene.

| Qué se comprueba | Comprobaciones | Errores |
|---|---:|---:|
| Claves sin repetir en las tres tablas | 3 | 0 |
| Recuentos iguales antes y después de unir | 3 | 0 |
| Relaciones y campos obligatorios | 4 | 0 |
| Códigos de CIQUAL: existen y tienen todos los valores | 1 | 0 |
| Grupos: coinciden con el alimento y existen | 2 | 0 |
| Rangos y coherencia de la nutrición | 4 | 0 |
| Alérgenos: lo desconocido no aparece como revisado ni como lista vacía | 2 | 0 |

Además, unas [pruebas automáticas](../../tests/test_base_datos.py) ejecutan todo el SQL con unas pocas filas inventadas cuyo resultado se conoce de antemano.

Para ver los resultados en la base: `SELECT * FROM gold.validacion;` y `SELECT * FROM gold.cobertura;`.

| Cobertura | Filas | Total | % |
|---|---:|---:|---:|
| Productos con energía | 28.265 | 29.573 | 95,6 |
| Productos con alérgenos declarados | 7.724 | 29.573 | 26,1 |
| Productos con grupo de alimentos | 21.582 | 29.573 | 73,0 |
| Productos asociados a un alimento | 7.321 | 29.573 | 24,8 |
| Recetas aptas para la primera versión | 6.386 | 12.412 | 51,5 |
| Recetas aptas con nutrición por ración | 3.139 | 6.386 | 49,2 |
| Recetas aptas con todos los ingredientes reconocidos | 2.761 | 6.386 | 43,2 |

Que solo el 25 % de los productos tenga alimento es esperable: una pizza o unas galletas rellenas no son un ingrediente de receta.

## Muestra de gold

`gold.receta`:

| titulo | minutos | comensales | cobertura_nutricion | kcal_racion | alergenos_detectados | alergenos_revisados |
|---|---:|---:|---:|---:|---|---|
| Budín de naranja en licuadora | 45 | 10 | 1,00 | 348 | gluten, huevo, leche | sí |
| Sopa de champiñones | 45 | 2 | 1,00 | 145 | apio, gluten | sí |
| Ensalada de naranja y queso fresco | 15 | 1 | 0,80 | 546 | pescado | no |

La tercera enseña por qué hacen falta las dos últimas columnas: lleva queso, pero esa línea no se reconoció y falta la leche. La lista puede estar incompleta, y `alergenos_revisados` lo avisa.

`gold.producto`:

| nombre | alimento | grupo | origen_grupo | energia_kcal | nutriscore | alergenos_declarados |
|---|---|---|---|---:|---|---|
| HACENDADO CALDO POLLO | caldo de pollo | salsa | alimento | 5 | b | apio |
| MILSANI YOGUR SABORES FRESA / LIMON / PINA | | lacteo | categoría | 39 | a | leche |

## Consultas para los usos definidos

**1. ¿Qué puedo cocinar con pasta, tomate triturado, cebolla, atún y ajo, en 30 minutos y sin huevo?**
Esperado: recetas revisadas, de 30 minutos o menos, con lo que falta. Obtenido:

| titulo | minutos | tengo | necesito | me_falta |
|---|---:|---:|---:|---|
| Mantequilla aromatizada con especias | 30 | 2 | 3 | margarina |
| Hogao colombiano | 15 | 2 | 3 | tomate |
| Hamburguesas vegetarianas de lentejas | 30 | 2 | 3 | lenteja cocida |
| Salsa de tomates asados | 15 | 2 | 3 | tomate |
| Salsa de chile habanero cremosa | 15 | 2 | 3 | aceite de girasol |

Se cumple. También muestra dos mejoras: las salsas salen arriba porque tienen pocos ingredientes, y el tomate triturado no se ofrece como sustituto del fresco.

**2. ¿Cuánto necesito de los espaguetis a la mantequilla si somos tres?**
Esperado: gramos por ingrediente. Obtenido casi entero: 300 g de pasta (un paquete típico son 500 g y la receta es para cinco), 60 g de queso rallado y 45 g de cebolla. «1 barra de Mantequilla» se queda sin gramos, porque una barra no tiene un peso fijo y no se inventa.

**3. ¿Qué tomates fritos declaran menos azúcar?**
Esperado: una lista ordenada con los alérgenos conocidos. Obtenido: de 3,2 a 4,4 g por 100 g, los cinco con alérgenos «no consta».

**4. ¿Qué recetas usan más grupos de alimentos?**
Esperado: las más variadas, para el primer objetivo. Obtenido: la empanada gallega de xoubas, con diez grupos, y cuatro recetas con nueve, entre ellas una pasta frola, que es una tarta de membrillo. Que salga una tarta indica que contar grupos no basta para medir variedad.

## Qué usará cada fase

| Fase | Tablas |
|---|---|
| 3. Estadística | `gold.receta`: tiempo, ingredientes y nutrición por categoría; revisión de los umbrales del 80 % y las 2.000 kcal |
| 4. Machine learning | `gold.receta` y `gold.receta_ingrediente` como características |
| Web | Las tres |

## Limitaciones y pendiente

- **Alérgenos:** sirven para descartar recetas y productos, nunca para garantizar que son seguros. Open Food Facts los tiene en una cuarta parte de los productos y puede estar incompleto: hay una galleta que declara huevo y no gluten.
- **Los pesos son estimaciones del equipo:** los de `data/reglas/` (una cebolla, 150 g; una cucharada, 12 g; un paquete de pasta, 500 g) necesitan revisión.
- **La nutrición supone el alimento tal como se vende.** No descuenta pieles ni huesos, ni el aceite de freír que no se consume.
- **Aves y pan apenas tienen recetas aptas** (1 y 47), porque la fuente de tiempos casi no las incluye.
- **CIQUAL es francesa.** Un alimento fresco apenas cambia, pero algunas variedades sí: el melón francés no es el español y se dejó con la mediana.
- **BEDCA:** ya no bloquea la actividad. Si alguien con la copia autorizada ejecuta su cuaderno, servirá para comparar los valores con una fuente española.
- **Licencia de los tiempos y comensales:** pendiente de consultar con el profesorado. Por eso no se incluye la base en el repositorio.
