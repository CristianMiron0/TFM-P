"""Ordena las recetas según lo que ya hay en la cesta. Es una regla sencilla y explicable.

La actividad 4 comparará sus modelos con este resultado.
"""

# Cada objetivo da puntos extra. Cambia el orden, nunca qué recetas son posibles.
# Para añadir otro: una línea aquí, su código en modelos.py y su opción en inicio.html.
OBJETIVOS = {
    "ninguno": lambda receta: 0,
    "variedad": lambda receta: 0.05 * len(receta["grupos_nuevos"]),
}


def proponer(candidatas, alimentos, objetivo="variedad", grupos=(), limite=30):
    """Devuelve las recetas con lo que se tiene, lo que falta y los grupos que añaden.

    «grupos» son los de toda la cesta: un yogur de limón no es ingrediente de ninguna
    receta, pero quien lo lleva ya tiene un lácteo.
    """
    disponibles = set(alimentos)
    grupos_en_cesta = set(grupos) | {
        i["grupo"] for receta in candidatas for i in receta["ingredientes"]
        if i["alimento"] in disponibles}

    propuestas = []
    for receta in candidatas:
        # Un diccionario conserva el orden y quita repetidos. Lo básico no se pide.
        necesarios = {i["alimento"] or i["texto"]: i["grupo"]
                      for i in receta["ingredientes"] if not i["es_basico"]}
        tengo = [nombre for nombre in necesarios if nombre in disponibles]
        if not tengo:
            continue
        faltan = [nombre for nombre in necesarios if nombre not in disponibles]
        nuevos = sorted({necesarios[nombre] for nombre in faltan} - grupos_en_cesta - {None})
        propuesta = receta | {"tengo": tengo, "faltan": faltan, "grupos_nuevos": nuevos}
        puntos = len(tengo) / len(necesarios) + OBJETIVOS[objetivo](propuesta)
        propuestas.append((puntos, propuesta))

    propuestas.sort(key=lambda p: (-p[0], -len(p[1]["tengo"]), p[1]["minutos"], p[1]["receta_id"]))
    return [propuesta for _, propuesta in propuestas[:limite]]
