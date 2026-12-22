# Modelo de datos

Base de datos PostgreSQL con cuatro capas: los originales están en ficheros (bronze) y las otras tres son esquemas de la base (`silver`, `modelo` y `gold`).

## Diagrama

```mermaid
erDiagram
    alimento ||--o{ alimento_alias : "se escribe como"
    alimento ||--o| alimento_nutricion : "tiene por 100 g"
    alimento |o--o{ producto : "se compra como"
    alimento |o--o{ receta_ingrediente : "aparece en"
    producto ||--o{ producto_alergeno : "declara"
    receta ||--o{ receta_ingrediente : "lleva"

    alimento {
        integer alimento_id PK
        text nombre UK
        text grupo
        numeric gramos_unidad
        text[] alergenos
    }
    alimento_alias {
        text clave PK
        integer alimento_id FK
    }
    alimento_nutricion {
        integer alimento_id PK, FK
        text fuente
        integer productos
        numeric energia_kcal
    }
    producto {
        text ean PK
        text nombre
        integer alimento_id FK
        text grupo
        numeric energia_kcal
    }
    producto_alergeno {
        text ean PK, FK
        text alergeno PK
    }
    receta {
        integer receta_id PK
        text titulo
        integer minutos
        integer comensales
    }
    receta_ingrediente {
        integer receta_id PK, FK
        integer linea PK
        text texto
        integer alimento_id FK
        numeric gramos
    }
```

El diagrama muestra el esquema `modelo`. `unidad_alias` no aparece porque solo traduce textos («cdas» → cucharada, 12 g) y ninguna tabla la referencia.

## Cómo leer las relaciones

| Relación | Tipo | Cómo se evita perder o repetir filas |
|---|---|---|
| Alimento y producto | uno a muchos, opcional | Un producto tiene un alimento o ninguno |
| Alimento y línea de receta | uno a muchos, opcional | Una línea sin alimento se conserva con su texto |
| Receta y línea | uno a muchos | Clave formada por receta y número de línea |
| Producto y alérgeno | uno a muchos | En gold se agrupan en una lista antes de unir |

Recetas y productos no se unen entre sí directamente. Sería una relación de muchos a muchos: 904 líneas con «patata» por 116 productos que son patatas darían más de 100.000 filas. Se pasa siempre por `alimento`.

**Normalización.** `modelo` guarda cada dato una sola vez, y así la base puede vigilar las relaciones. `gold` repite a propósito el nombre del alimento o el grupo, para que la web y los análisis lean una tabla sin hacer uniones.

## Diccionario de gold

En las tres tablas, un valor vacío (`NULL`) significa «no lo sabemos». Nunca significa cero ni «no lleva».

### gold.producto

**Una fila es** un producto de la tienda. **Clave:** `ean`. **Uso:** cesta, ficha de producto y alternativas.

| Campo | Tipo | Significado | ¿Vacío? | Origen |
|---|---|---|---|---|
| `ean` | texto | Código de barras de 13 cifras | no | AESAN |
| `nombre` | texto | Nombre comercial o, si falta, denominación legal | no | AESAN |
| `marca` | texto | Marca | sí | AESAN |
| `categoria`, `subcategoria` | texto | Clasificación del producto | no | AESAN |
| `alimento_id`, `alimento` | entero, texto | Alimento genérico al que equivale | sí | Reglas del equipo |
| `grupo` | texto | Grupo de alimentos | sí | Reglas del equipo |
| `origen_grupo` | texto | `alimento`: el grupo es el de su alimento. `categoría`: sale de la sección de la tienda | sí, si no hay grupo | Calculado |
| `energia_kcal` | número | kcal por 100 g o 100 ml | sí | La etiqueta que indique `origen_nutricion` |
| `grasa_g`, `saturadas_g`, `hidratos_g`, `azucares_g`, `proteinas_g`, `sal_g` | número | Gramos por 100 g o 100 ml | sí | Igual que la energía |
| `origen_nutricion` | texto | `AESAN` u `Open Food Facts`; nunca se mezclan en un producto | sí | Calculado |
| `nutriscore` | texto | De `a` a `e` | sí | Open Food Facts |
| `alergenos_declarados` | lista de textos | Alérgenos que constan, de los 14 obligatorios en la UE | sí | Open Food Facts |

### gold.receta

**Una fila es** una receta. **Clave:** `receta_id`. **Uso:** proponer recetas, estadística y modelos.

| Campo | Tipo | Significado | ¿Vacío? | Origen |
|---|---|---|---|---|
| `receta_id` | entero | Identificador | no | Silver |
| `titulo`, `categoria`, `subcategoria`, `pasos`, `url` | texto | Datos de la receta | no | Community Recipe Dataset |
| `minutos`, `comensales` | entero | Duración total y raciones | sí | RecetasDeLaAbuel@ |
| `ingredientes` | entero | Líneas de ingredientes; 0 si no se pudieron separar | no | Recuento |
| `ingredientes_reconocidos` | entero | Líneas con alimento | no | Recuento |
| `grupos_distintos` | entero | Grupos de alimentos, sin contar básicos | no | Recuento |
| `cobertura_nutricion` | número | De 0 a 1: líneas no básicas con nutrición calculada | sí | Calculado |
| `kcal_racion` | número | kcal por persona | sí | Suma de gramos × kcal ÷ 100, dividida entre comensales |
| `grasa_racion_g`, `saturadas_racion_g`, `hidratos_racion_g`, `azucares_racion_g`, `proteinas_racion_g` | número | Gramos por persona | sí | Igual que las kcal |
| `alergenos_detectados` | lista de textos | Alérgenos típicos de los alimentos reconocidos | sí | Reglas del equipo |
| `alergenos_revisados` | sí/no | Todas las líneas se han reconocido | no | Calculado |
| `apta_mvp` | sí/no | Tiene tiempo, comensales e ingredientes separados | no | Calculado |

No hay sal por ración: las recetas dicen «una pizca» o «al gusto» y el resultado sería engañoso.

### gold.receta_ingrediente

**Una fila es** una línea de ingredientes de una receta. **Clave:** `receta_id` + `linea`. **Uso:** lista de la compra y cantidades. Un alimento puede aparecer en dos líneas de la misma receta: para contar alimentos hay que usar `DISTINCT`.

| Campo | Tipo | Significado | ¿Vacío? | Origen |
|---|---|---|---|---|
| `receta_id`, `linea` | entero | Receta y posición de la línea | no | Silver |
| `texto` | texto | La línea original | no | RecetasDeLaAbuel@ |
| `alimento_id`, `alimento`, `grupo` | entero, texto | Alimento reconocido | sí | Reglas del equipo |
| `cantidad`, `unidad` | número, texto | Lo que dice la línea | sí | Leído del texto |
| `gramos` | número | Peso estimado para toda la receta | sí | El escrito entre paréntesis o, si no hay, cantidad × gramos de la unidad, de la pieza o del envase |
| `gramos_por_persona` | número | Para ajustar a otros comensales | sí | `gramos` ÷ `comensales` |
| `es_basico` | sí/no | Agua, sal, especias o hierbas: no cuentan como falta | no | Grupo del alimento |

## Condiciones para usar estos datos

1. Lee de `gold`, no de `silver` ni de `modelo`.
2. Para proponer recetas, filtra por `apta_mvp`.
3. Con una alergia, exige `alergenos_revisados` y descarta las que contengan el alérgeno. Avisa siempre de que hay que mirar la etiqueta.
4. No sustituyas un vacío por cero.
5. No escribas en estas tablas: se borran en cada carga. Los datos de las personas usuarias irán en otro esquema.
6. Si cambia el significado de un campo, actualiza este documento y [decisiones.md](decisiones.md).

## Periodo y actualización

| Fuente | Datos de | Actualización de la fuente |
|---|---|---|
| AESAN | 2022 | sin calendario conocido |
| Open Food Facts | descarga del 22/12/2026 | diaria |
| Community Recipe Dataset | versión de 2021 | ninguna prevista |
| RecetasDeLaAbuel@ | 2024 | ninguna prevista |

Lo implementado es una reconstrucción completa a mano, con un comando. No hay actualización automática. Bastaría con repetirla cuando se descargue una versión nueva de Open Food Facts.
