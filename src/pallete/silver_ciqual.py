"""Limpieza de CIQUAL 2020, la tabla francesa de composición de alimentos genéricos (ANSES)."""

import pandas as pd

from pallete import rutas

ENERGIA = "Energy, Regulation EU No 1169/2011 (kcal/100g)"
COLUMNAS = {
    "alim_code": "codigo",
    "alim_nom_eng": "nombre",
    "alim_grp_nom_eng": "grupo",
    ENERGIA: "energia_kcal",
    "Fat (g/100g)": "grasa_g",
    "FA saturated (g/100g)": "saturadas_g",
    "Carbohydrate (g/100g)": "hidratos_g",
    "Sugars (g/100g)": "azucares_g",
    "Protein (g/100g)": "proteinas_g",
    "Fibres (g/100g)": "fibra_g",
    "Alcohol (g/100g)": "alcohol_g",
    "Organic acids (g/100g)": "acidos_g",
}
# kcal que aporta un gramo de cada componente, según el Reglamento (UE) 1169/2011, anexo XIV.
KCAL_POR_GRAMO = {"grasa_g": 9, "hidratos_g": 4, "proteinas_g": 4, "fibra_g": 2,
                  "alcohol_g": 7, "acidos_g": 3}


def a_numero(valores):
    """Lee la coma decimal. «-» es desconocido; «traces» y «< 0,5» son casi nada: cero."""
    texto = valores.astype("string").str.strip().replace({"-": pd.NA, "": pd.NA, "traces": "0"})
    texto = texto.str.replace(r"^<.*", "0", regex=True).str.replace(",", ".")
    return pd.to_numeric(texto, errors="raise").astype("Float64")


def limpiar_ciqual(original):
    tabla = original[list(COLUMNAS)].rename(columns=COLUMNAS)
    for campo in list(COLUMNAS.values())[3:]:
        tabla[campo] = a_numero(tabla[campo])
    # Sin grasa no hay grasa saturada, y sin hidratos no hay azúcares.
    tabla.loc[tabla["grasa_g"].eq(0).fillna(False), "saturadas_g"] = 0
    tabla.loc[tabla["hidratos_g"].eq(0).fillna(False), "azucares_g"] = 0
    # A muchos alimentos les falta la energía, pero no sus componentes: se calcula con ellos.
    # Los ácidos orgánicos apenas cuentan, así que si no constan no impiden el cálculo.
    calculada = sum(tabla[campo].fillna(0) * kcal if campo == "acidos_g" else tabla[campo] * kcal
                    for campo, kcal in KCAL_POR_GRAMO.items())
    tabla["energia_calculada"] = tabla["energia_kcal"].isna() & calculada.notna()
    tabla["energia_kcal"] = tabla["energia_kcal"].fillna(calculada.round(1))
    # El original repite el código 9621, la segunda vez sin ningún valor.
    tabla = tabla[tabla["codigo"].ne(9621) | tabla["proteinas_g"].notna()]
    if not tabla["codigo"].is_unique:
        raise ValueError("CIQUAL: hay códigos repetidos.")
    return tabla.drop(columns="acidos_g")


def leer_ciqual():
    return pd.read_excel(rutas.CIQUAL, engine="calamine")
