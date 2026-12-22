# Aplicación web

Primera versión de Pallete: el recorrido completo, con reglas sencillas. No hay todavía modelos, consejos escritos por un LLM ni cuentas de usuario.

## Cómo viaja la información

```mermaid
flowchart LR
    N["Navegador<br/>guarda cesta y respuestas"] -->|"alimentos, tiempo, alergias"| A["app.py<br/>API"]
    A --> D["datos.py"]
    D -->|"con DATABASE_URL"| G[("gold")]
    D -->|"sin ella"| E["ejemplo.json"]
    A --> R["recomendar.py<br/>ordena"]
    A -->|JSON| N
```

`datos.py` tiene dos clases con los mismos métodos, una para la base y otra para el ejemplo. El resto del código no sabe cuál usa. Si la base está configurada y no responde, la web lo dice: nunca muestra el ejemplo como si fuera real.

## Pantallas

| Pantalla | Qué hace la persona | Lee |
|---|---|---|
| `/` | Indica comensales, tiempo, objetivo y alergias | nada |
| `/cesta` | Busca y añade productos; ve qué grupos de alimentos cubre | `gold.producto` |
| `/recetas` | Ve recetas para su cesta y qué le falta | `gold.receta`, `gold.receta_ingrediente` |
| `/recetas/{id}` | Ajusta comensales, marca lo que tiene y añade lo que falta | las mismas |
| `/semana` | Revisa las recetas elegidas y la lista de la compra | nada |

Cada grupo de alimentos tiene un color en todas las pantallas. El resto de la interfaz es neutra para que esos colores se entiendan.

## API

Con el servidor en marcha, <http://localhost:8000/docs> permite probarla.

| Petición | Devuelve |
|---|---|
| `GET /api/productos?texto=tomate` | Productos que contienen esas palabras |
| `POST /api/recetas` | Recetas posibles, ordenadas, con lo que se tiene y lo que falta |
| `GET /api/recetas/{id}` | Una receta completa |

## Cómo se ordenan las recetas

1. Se descartan las que no caben en el tiempo. Con una alergia, también las que contienen el alérgeno y las que tienen algún ingrediente sin reconocer.
2. Cada receta suma la parte de sus ingredientes que ya está en la cesta. Con 2 de 4, 0,5 puntos.
3. El objetivo suma puntos extra. «Comer más variado» da 0,05 por cada grupo de alimentos que aún no está en la cesta.

Añadir «perder peso» o «ganar músculo» será otra línea en `OBJETIVOS`, dentro de [recomendar.py](../src/pallete/web/recomendar.py). Antes hay que acordar su regla, y solo podrá usar recetas con nutrición: hoy, 2.772 de 6.386.

Esta regla será la referencia que los modelos de la actividad 4 tendrán que superar.

## Qué falta

- **La nutrición de toda la cesta.** El catálogo no dice cuánto pesa cada envase. Por ahora se ve por 100 g en cada producto.
- **La mitad de los productos no colorea la paleta.** El 73 % tiene grupo, pero dulces, salsas y grasas no tienen color a propósito: queda un 52 %. Los platos preparados y las bebidas siguen sin grupo.
- **Solo el 25 % sirve para buscar recetas**, porque para eso hay que saber qué alimento es. La pantalla de la cesta lo avisa.
- **Las recetas muy cortas salen arriba.** Una de un solo ingrediente que ya se tiene queda la primera.
- Alternativas opcionales, preferencias, consejos y varios perfiles por hogar.
