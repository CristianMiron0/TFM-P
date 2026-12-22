"""Limpieza de recetas y unión con la fuente que aporta tiempo y comensales.

Las dos fuentes proceden de recetasgratis.net, así que la dirección web de cada receta
sirve de clave para unirlas.
"""

import ast

import pandas as pd

from pallete import rutas

COLUMNAS = {
    "Dish_Title": "titulo",
    "Recipe_category": "categoria",
    "Recipe_subcategory": "subcategoria",
    "Recipe_ingredients": "ingredientes_texto",
    "Recipe": "pasos",
    "Source": "url",
}


def normalizar_url(direcciones):
    """Quita lo que puede variar sin cambiar de página: protocolo, www y barra final."""
    return (direcciones.astype("string").str.strip().str.lower()
            .str.replace(r"^https?://(www\.)?", "", regex=True).str.rstrip("/"))


def a_minutos(duraciones):
    """Convierte textos como «1h 30m», «45 m» o «2h» en minutos. Lo ilegible queda ausente."""
    patron = r"^(?:(\d+)\s*hr?)?\s*(?:(\d+)\s*(?:ms?|min?)?)?$"
    partes = (duraciones.astype("string").str.strip().str.lower()
              .str.extract(patron).apply(pd.to_numeric).astype("Int64"))
    minutos = partes[0].fillna(0) * 60 + partes[1].fillna(0)
    return minutos.where(minutos > 0)


def a_lista(texto):
    """Lee la lista de ingredientes, que viene escrita como una lista de Python."""
    try:
        lista = ast.literal_eval(texto)
    except (ValueError, SyntaxError):
        return []
    if not isinstance(lista, list):
        return []
    return [str(linea).strip() for linea in lista if str(linea).strip()]


def limpiar_recetas(original, abuela):
    """Devuelve dos tablas: una fila por receta y una fila por línea de ingrediente."""
    # Se deja fuera Recipe_author: es un dato personal que Pallete no necesita.
    recetas = original[list(COLUMNAS)].rename(columns=COLUMNAS)
    recetas = recetas.dropna(subset=["ingredientes_texto"]).copy()
    for campo in recetas:
        recetas[campo] = recetas[campo].astype("string").str.strip()
    recetas["titulo"] = recetas["titulo"].str.replace(r"^Receta de\s+", "", regex=True, case=False)
    recetas["clave"] = normalizar_url(recetas["url"])
    if not recetas["clave"].is_unique:
        raise ValueError("Recetas: hay direcciones web repetidas.")

    extra = pd.DataFrame({
        "clave": normalizar_url(abuela["URL"]),
        "minutos": a_minutos(abuela["Duracion"]),
        "comensales": pd.to_numeric(
            abuela["Comensales"].astype("string").str.extract(r"^(\d+)")[0]).astype("Int64"),
        "lista": abuela["Ingredientes"],
    }).drop_duplicates("clave")

    recetas = recetas.merge(extra, on="clave", how="left", validate="one_to_one")
    recetas.insert(0, "receta_id", range(1, len(recetas) + 1))

    lineas = recetas[["receta_id", "lista"]].dropna()
    lineas = lineas.assign(texto=lineas["lista"].map(a_lista)).explode("texto").dropna(subset="texto")
    lineas["linea"] = lineas.groupby("receta_id").cumcount() + 1
    recetas["ingredientes_separados"] = recetas["receta_id"].isin(lineas["receta_id"])
    return (recetas.drop(columns=["clave", "lista"]),
            lineas[["receta_id", "linea", "texto"]].reset_index(drop=True))


def leer_recetas():
    return pd.read_csv(rutas.RECETAS, sep=";"), pd.read_csv(rutas.RECETAS_ABUELA)
