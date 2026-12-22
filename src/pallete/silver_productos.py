"""Limpieza de las dos fuentes de productos con código de barras: AESAN y Open Food Facts."""

import pandas as pd

from pallete import rutas

NUTRIENTES = [
    "energia_kj", "energia_kcal", "grasa_g", "saturadas_g",
    "hidratos_g", "azucares_g", "proteinas_g", "sal_g",
]

# Los encabezados del Excel llevan saltos de línea; las ocho últimas columnas son los nutrientes.
COLUMNAS_AESAN = {
    "EAN": "ean",
    "Nombre comercial": "nombre",
    "Marca": "marca",
    "Denominacion Legal": "denominacion_legal",
    "Lista de ingredientes": "ingredientes",
    "Categoría": "categoria",
    "Subcategoría": "subcategoria",
}

COLUMNAS_OFF = {
    "code": "ean",
    "product_name": "nombre",
    "brands": "marca",
    "quantity": "cantidad",
    "main_category_en": "categoria",
    "ingredients_text": "ingredientes",
    "allergens_en": "alergenos",
    "traces_en": "trazas",
    "nutriscore_grade": "nutriscore",
    "energy-kj_100g": "energia_kj",
    "energy-kcal_100g": "energia_kcal",
    "fat_100g": "grasa_g",
    "saturated-fat_100g": "saturadas_g",
    "carbohydrates_100g": "hidratos_g",
    "sugars_100g": "azucares_g",
    "proteins_100g": "proteinas_g",
    "salt_100g": "sal_g",
}


def normalizar_ean(codigos):
    """Devuelve los códigos como texto de 13 cifras, con los ceros iniciales.

    AESAN guarda el código como número y pierde esos ceros. Con la misma longitud en las
    dos fuentes, el mismo producto tiene el mismo código y se puede unir.
    """
    return codigos.astype("string").str.strip().str.zfill(13)


def ean_valido(codigo):
    """Comprueba la longitud y la última cifra, que se calcula a partir de las doce anteriores."""
    if not (codigo.isascii() and codigo.isdigit() and len(codigo) == 13):
        return False
    # Los códigos comerciales más cortos tienen ocho cifras; uno menor es un número interno.
    if len(codigo.lstrip("0")) < 7:
        return False
    suma = sum(int(cifra) * (3 if posicion % 2 else 1)
               for posicion, cifra in enumerate(codigo[:12]))
    return (10 - suma % 10) % 10 == int(codigo[12])


def limpiar_textos(tabla):
    """Deja un solo espacio entre palabras y convierte los textos vacíos en ausentes.

    También quita caracteres de control: Open Food Facts trae alguno y PostgreSQL los rechaza.
    """
    for campo in tabla.select_dtypes(include=["object", "string"]):
        tabla[campo] = (tabla[campo].astype("string")
                        .str.replace(r"[\x00-\x1f\s]+", " ", regex=True).str.strip().replace("", pd.NA))
    return tabla


def limpiar_aesan(original):
    """Conserva todos los productos, aunque les falte algún nutriente."""
    encabezados_nutrientes = list(original.columns[-len(NUTRIENTES):])
    tabla = original[[*COLUMNAS_AESAN, *encabezados_nutrientes]].copy()
    tabla.columns = [*COLUMNAS_AESAN.values(), *NUTRIENTES]
    for campo in NUTRIENTES:
        # Hay un «5,8» escrito con coma. Un texto ilegible detiene el proceso en vez de borrarse.
        texto = tabla[campo].astype("string").str.strip().replace("", pd.NA)
        tabla[campo] = pd.to_numeric(texto.str.replace(",", "."), errors="raise").astype("Float64")
    tabla["ean"] = normalizar_ean(tabla["ean"])
    tabla = limpiar_textos(tabla)
    tabla["nutricion_completa"] = tabla[NUTRIENTES].notna().all(axis=1)
    if not tabla["ean"].is_unique or not tabla["ean"].map(ean_valido).all():
        raise ValueError("AESAN: hay códigos de barras repetidos o no válidos.")
    return tabla


def limpiar_open_food_facts(trozos):
    """Filtra España y elimina códigos no válidos. Recibe el fichero en trozos por su tamaño.

    Devuelve la tabla y los recuentos de cada paso.
    """
    espana = [
        trozo[trozo["countries_en"].str.contains("Spain", case=False, na=False)]
        for trozo in trozos
    ]
    tabla = pd.concat(espana)[list(COLUMNAS_OFF)].rename(columns=COLUMNAS_OFF)
    recuentos = {"filas de España": len(tabla)}
    for campo in NUTRIENTES:
        tabla[campo] = pd.to_numeric(tabla[campo], errors="coerce").astype("Float64")
    tabla["ean"] = normalizar_ean(tabla["ean"])
    tabla = limpiar_textos(tabla)
    valido = tabla["ean"].map(ean_valido, na_action="ignore").fillna(False).astype(bool)
    recuentos["código no válido"] = int((~valido).sum())
    tabla = tabla[valido]
    # Si un código se repite, se conserva la ficha con más campos informados.
    orden = tabla.notna().sum(axis=1).sort_values(ascending=False, kind="stable").index
    unica = tabla.loc[orden].drop_duplicates("ean").sort_values("ean")
    recuentos["código repetido"] = len(tabla) - len(unica)
    # Datos de la comunidad: una cantidad imposible se deja como desconocida.
    gramos = [campo for campo in NUTRIENTES if campo.endswith("_g")]
    imposibles = unica[NUTRIENTES].lt(0)
    imposibles[gramos] |= unica[gramos].gt(100)
    # 100 g de grasa pura aportan 900 kcal (unos 3.766 kJ); se deja margen por redondeo.
    imposibles["energia_kcal"] |= unica["energia_kcal"].gt(950)
    imposibles["energia_kj"] |= unica["energia_kj"].gt(3975)
    imposibles = imposibles.fillna(False).astype(bool)
    recuentos["valores imposibles vaciados"] = int(imposibles.sum().sum())
    unica[NUTRIENTES] = unica[NUTRIENTES].mask(imposibles)
    unica["nutricion_completa"] = unica[NUTRIENTES].notna().all(axis=1)
    return unica.reset_index(drop=True), recuentos


def leer_aesan():
    return pd.read_excel(rutas.AESAN, sheet_name="DATOS", header=1, usecols="A:S",
                         dtype={"EAN": str})


def leer_open_food_facts():
    return pd.read_csv(rutas.OPEN_FOOD_FACTS, sep="\t", dtype=str, chunksize=200_000,
                       usecols=[*COLUMNAS_OFF, "countries_en"], quoting=3)
