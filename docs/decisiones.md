# Decisiones

Registro de cambios relevantes y su motivo, del más reciente al más antiguo.

## 22/12/2026

### Pallete es la idea definitiva

Se elige la idea 6 y se escribe «Pallete». Las entregas 0 y 1 y sus cuadernos conservan «Palette», el nombre que tenían entonces, igual que los ficheros originales de BEDCA.

### PostgreSQL como base de datos

- **Por qué:** comprueba claves y relaciones, varias personas pueden usarla a la vez y sirve tanto para el análisis como para la web. Una futura aplicación móvil consultaría el mismo servidor.
- **Alternativas:** SQLite es más fácil de instalar, pero menos estricta con los tipos. DuckDB es excelente para analizar, pero no está pensada para atender una web con varios usuarios.
- **Coste:** hay que instalarla o arrancarla con Docker.
- **Pendiente:** la guía pide el motor trabajado o acordado en el módulo. Hay que confirmarlo con el profesorado.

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
