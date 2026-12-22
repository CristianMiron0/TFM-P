"""Cada prueba protege una decisión de limpieza que afecta a lo que vería una persona."""

import pandas as pd
import pytest

from pallete.silver_ciqual import COLUMNAS as COLUMNAS_CIQUAL, limpiar_ciqual
from pallete.silver_productos import (
    COLUMNAS_AESAN, COLUMNAS_OFF, NUTRIENTES, ean_valido, limpiar_aesan,
    limpiar_open_food_facts, normalizar_ean)
from pallete.silver_recetas import a_lista, a_minutos, limpiar_recetas

EAN_A, EAN_B = "8410100061009", "5000159532921"


def fila_aesan(ean, nutrientes):
    fila = {campo: "texto " for campo in COLUMNAS_AESAN}
    return fila | {"EAN": ean} | dict(zip(NUTRIENTES, nutrientes))


def fila_off(code, **cambios):
    fila = {campo: None for campo in COLUMNAS_OFF}
    return fila | {"code": code, "countries_en": "Spain"} | cambios


def test_ean_recupera_los_ceros_iniciales():
    assert normalizar_ean(pd.Series(["12000171741"])).tolist() == ["0012000171741"]


@pytest.mark.parametrize("codigo, esperado", [
    (EAN_A, True), ("8410100061008", False), ("texto", False)])
def test_ean_valido(codigo, esperado):
    assert ean_valido(codigo) is esperado


def test_aesan_conserva_productos_sin_nutrientes_y_lee_la_coma():
    tabla = limpiar_aesan(pd.DataFrame([
        fila_aesan(EAN_A, [1, 1, 9, "5,8", 1, 1, 1, 0]),
        fila_aesan(EAN_B, [None] * 8)]))
    assert tabla["nutricion_completa"].tolist() == [True, False]
    assert tabla["saturadas_g"].iloc[0] == 5.8
    assert tabla["sal_g"].iloc[0] == 0 and pd.isna(tabla["sal_g"].iloc[1])


def test_aesan_rechaza_codigos_repetidos():
    with pytest.raises(ValueError):
        limpiar_aesan(pd.DataFrame([fila_aesan(EAN_A, [1] * 8)] * 2))


def test_off_filtra_repetidos_y_valores_imposibles():
    trozo = pd.DataFrame([
        fila_off(EAN_A),
        fila_off(EAN_A, product_name="Caldo", fat_100g="1"),
        fila_off(EAN_B, sugars_100g="250"),
        fila_off("123"),
        fila_off(EAN_B, countries_en="France")])
    tabla, recuentos = limpiar_open_food_facts([trozo])
    assert sorted(tabla["ean"]) == [EAN_B, EAN_A]
    assert tabla.set_index("ean").loc[EAN_A, "nombre"] == "Caldo"
    assert pd.isna(tabla.set_index("ean").loc[EAN_B, "azucares_g"])
    assert recuentos["código no válido"] == 1 and recuentos["código repetido"] == 1


def test_off_no_convierte_un_alergeno_desconocido_en_ausencia():
    tabla, _ = limpiar_open_food_facts([pd.DataFrame([fila_off(EAN_A)])])
    assert pd.isna(tabla["alergenos"].iloc[0])


def test_textos_sin_caracteres_de_control():
    tabla, _ = limpiar_open_food_facts([pd.DataFrame([fila_off(EAN_A, product_name="Pan\x00  de\nmolde")])])
    assert tabla["nombre"].iloc[0] == "Pan de molde"


def test_minutos():
    textos = pd.Series(["1h 30m", "45 m", "2h", "20 min", "3 a 4 m", None])
    assert a_minutos(textos).tolist() == [90, 45, 120, 20, pd.NA, pd.NA]


def test_lista_ilegible_no_inventa_ingredientes():
    assert a_lista("['1 cebolla', ' Sal ']") == ["1 cebolla", "Sal"]
    assert a_lista("1 cebolla") == []


def test_recetas_se_unen_por_direccion_sin_multiplicar_filas():
    original = pd.DataFrame({
        "Dish_Title": ["Receta de Lentejas", "Receta de Arroz", "Consejo"],
        "Recipe_author": "Nombre", "Recipe_category": "c", "Recipe_subcategory": "s",
        "Recipe_ingredients": ["1 cebollaSal", "Arroz", None], "Recipe": "1- Cocer",
        "Source": ["https://www.x.net/a.html", "https://www.x.net/b.html", "https://www.x.net/c"]})
    abuela = pd.DataFrame({
        "URL": ["http://x.net/a.html", "http://x.net/a.html"], "Duracion": ["1h 30m", "5m"],
        "Comensales": ["4 comensales"] * 2, "Ingredientes": ["['1 cebolla', 'Sal']"] * 2})
    recetas, lineas = limpiar_recetas(original, abuela)
    assert recetas["titulo"].tolist() == ["Lentejas", "Arroz"]
    assert recetas["minutos"].tolist() == [90, pd.NA]
    assert lineas["texto"].tolist() == ["1 cebolla", "Sal"]
    assert "Recipe_author" not in recetas


def test_ciqual_lee_sus_simbolos_y_calcula_la_energia_que_falta():
    def fila(*valores):
        return dict(zip(COLUMNAS_CIQUAL, valores))
    # código, nombre, grupo, kcal, grasa, saturadas, hidratos, azúcares, proteínas, fibra, alcohol, ácidos
    tabla = limpiar_ciqual(pd.DataFrame([
        fila(1, "Con energía", "g", "80,5", "0,18", "traces", "16,2", "< 0,5", "2,16", "1,8", "0", "-"),
        fila(2, "Sin energía", "g", "-", "1", "-", "10", "-", "2", "3", "1", "2"),
        fila(3, "Sin grasa", "g", "-", "< 0,5", "-", "0", "-", "-", "0", "0", "-")]))
    assert tabla["energia_kcal"].iloc[:2].tolist() == [80.5, 9 + 40 + 8 + 6 + 7 + 6]
    assert tabla["energia_calculada"].tolist() == [False, True, False]
    assert tabla["azucares_g"].iloc[0] == 0 and pd.isna(tabla["azucares_g"].iloc[1])
    # Sin grasa no hay saturadas, pero sin proteínas conocidas no se puede calcular la energía.
    assert tabla["saturadas_g"].iloc[2] == 0 and pd.isna(tabla["energia_kcal"].iloc[2])
