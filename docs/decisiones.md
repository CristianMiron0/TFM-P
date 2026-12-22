# Decisiones

Registro de cambios relevantes y su motivo, del más reciente al más antiguo.

## 22/12/2026

### Pallete es la idea definitiva

Se elige la idea 6 y se escribe «Pallete». Las entregas 0 y 1 y sus cuadernos conservan «Palette», el nombre que tenían entonces, igual que los ficheros originales de BEDCA.

### La web usa FastAPI y JavaScript sin framework

- **Por qué:** el equipo ya trabaja en Python y FastAPI documenta la API por sí solo. Cinco pantallas sencillas no justifican React ni un paso de compilación.
- **Para el móvil:** el servidor entrega los datos en JSON, así que una aplicación podría usar la misma API.
- **Alternativa:** Streamlit es más rápido para empezar, pero deja poco control sobre el diseño.

### Las respuestas de la persona se quedan en su navegador

Las alergias son datos de salud. El servidor las recibe para filtrar recetas y no las guarda. El coste es que la cesta no pasa de un dispositivo a otro.

### El primer objetivo es comer con más variedad

Se puede medir por grupos de alimentos y no promete resultados físicos. Después se añadirán otros, como perder peso o ganar músculo. El objetivo elegido determinará qué se propone, sin crear una aplicación ni un modelo para cada uno.

### Recetas y productos se unen por el nombre del alimento

- **Por qué:** las recetas no tienen códigos de barras. Los dos lados apuntan a una lista propia de 333 alimentos genéricos.
- **Criterio:** los nombres deben coincidir enteros, sin acentos, plurales ni adjetivos. Una línea sin reconocer se ve; una mal relacionada puede ocultar un alérgeno.
- **Coste:** queda sin reconocer el 17 % de las líneas. Se mejora añadiendo sinónimos a `data/reglas/alimentos.csv`.

### El grupo de un producto puede salir de su sección en la tienda

- **Por qué:** un yogur de limón no es ingrediente de ninguna receta, pero sí es un lácteo. Exigir un alimento dejaba sin grupo al 82 % de los productos.
- **Criterio:** primero cuenta el alimento y después la sección, según `data/reglas/categorias.csv`. Ante la duda (un cóctel de frutos secos y maíz, un yogur de soja), se queda vacío. `origen_grupo` dice de dónde salió.
- **Límite:** el grupo sirve para medir variedad. Para buscar recetas o alérgenos hace falta el alimento.

### El código de barras solo completa productos, y es opcional

Une AESAN con Open Food Facts para traer alérgenos y Nutri-Score. Unir por nombre sería menos fiable, porque muchos productos de marcas distintas se llaman igual. Si falta Open Food Facts, el resto funciona.

### La nutrición de los alimentos frescos viene de CIQUAL

- **Por qué:** es una tabla oficial de alimentos genéricos con licencia abierta (CC BY 4.0), así que el proyecto se puede repetir y publicar. BEDCA es española, pero reserva sus derechos.
- **Criterio:** el equivalente se elige a mano. Los elaborados siguen con la mediana de los productos vendidos en España, porque un chorizo o un tomate frito cambian de un país a otro. Una mediana poco creíble se descarta.
- **Coste:** es francesa y está en inglés. Hay que revisar cada código nuevo.

### Un dato que falta se muestra como desconocido

La nutrición de una receta solo aparece con el 80 % de sus ingredientes calculados, si lo que falta no pesa más del 20 % y hasta 2.000 kcal por ración. Los tres límites son provisionales.

### El peso escrito en la receta manda sobre el estimado

- **Por qué:** «1 lata de tomate (500 gr)» ya dice cuánto pesa. Solo si no lo dice se usa el envase típico de `data/reglas/alimentos.csv`.
- **Límite:** los envases típicos son estimaciones. Sin un tamaño habitual, o con más de cuatro envases, no se calculan los gramos.

### PostgreSQL como base de datos

- **Por qué:** comprueba claves y relaciones, varias personas pueden usarla a la vez y sirve tanto para el análisis como para la web. Una futura aplicación móvil consultaría el mismo servidor.
- **Alternativas:** SQLite es más fácil de instalar, pero menos estricta con los tipos. DuckDB es excelente para analizar, pero no está pensada para atender una web con varios usuarios.
- **Coste:** hay que instalarla o arrancarla con Docker.
- **Acordado:** el profesorado acepta cualquier base de datos SQL.

### Una nueva silver, generada con código en `src/`

Las tablas de la actividad 1 no se podían unir. Los cuadernos quedan como exploración y evidencia. La limpieza que alimenta SQL pasa a `src/pallete/`, donde se puede probar y repetir con un comando.

### Silver conserva las filas incompletas

Una casilla vacía no obliga a perder el producto. Cada tabla indica en `nutricion_completa` si tiene los ocho valores, y gold decidirá qué necesita cada uso.

### AESAN es el catálogo principal; Open Food Facts lo completa

AESAN tiene nombres y etiquetas en español con una estructura uniforme. Open Food Facts aporta alérgenos y Nutri-Score mediante el código de barras.

### Código de barras con 13 cifras

Se completa con ceros a la izquierda en las dos fuentes, y se comprueba su última cifra de control.

### Tiempo y comensales desde una segunda fuente

Se unen por la dirección web de la receta. La licencia de esa fuente no está clara: los ficheros no se suben al repositorio hasta consultarlo con el profesorado.

### Se retira el autor de las recetas

Es un dato personal que Pallete no necesita.
