# Pallete: definición del proyecto

## Problema y usuario

Las personas adultas que hacen su propia compra encuentran la información nutricional repartida en etiquetas y consejos generales. Saben qué quieren (comer más variado, perder peso, ganar músculo), pero no cómo se traduce eso en una cesta y en comidas concretas.

## Qué hace

Pallete acompaña la compra online. Relaciona lo que la persona añade a la cesta, lo que ya tiene en casa y lo que puede cocinar. Informa y propone; nunca clasifica un alimento como bueno o malo, y la decisión es siempre de la persona.

## Primera versión (MVP)

1. Preguntas iniciales: comensales, tiempo, alergias y un objetivo.
2. Cesta con productos reales y su información nutricional.
3. Recetas que aprovechan la cesta y respetan el tiempo disponible.
4. Lista de ingredientes que faltan, ajustada a los comensales.

**Primer objetivo:** comer con más variedad. Se puede medir por grupos de alimentos y no promete resultados físicos.

## Qué queda para después

| Pieza | Cuándo | Motivo |
|---|---|---|
| Aprender los gustos | Actividad 4 | Hacen falta datos previos para entrenar |
| Consejos redactados por un LLM | Actividad 6 | Tiene su propio módulo |
| Más objetivos: perder peso, ganar músculo | Tras el primero | Cada uno cambia qué se propone y necesita sus propias reglas |
| Varios perfiles por hogar | Tras el núcleo | Ampliación |
| Aplicación móvil | Si hay tiempo | La web se diseñará para poder reutilizar su servidor |

Quedan fuera las dietas clínicas, el seguimiento de lo consumido y las predicciones sobre el cuerpo.

## Por qué esta idea

Era la idea 6 de la [actividad 0](entregas/00_ideas.md). La actividad 1 confirmó datos reales de productos y recetas en español, y que el código de barras relaciona las dos fuentes de productos.

## Límites conocidos

- Un alérgeno no declarado es un dato desconocido. Pallete no dirá que un producto es seguro.
- Los productos de AESAN son de 2022: pueden haber cambiado o no estar a la venta.
- Solo 6.386 de 12.412 recetas tienen tiempo y comensales, y casi ninguna es de aves.
- De esas 6.386, solo 2.282 tienen nutrición por ración y 2.102 tienen todos los ingredientes reconocidos. Con una alergia, solo se usan estas últimas.
- AESAN no da ningún nutriente para 1.420 de sus 2.383 frutas, hortalizas y legumbres. Su nutrición tendrá que venir de alimentos genéricos.
