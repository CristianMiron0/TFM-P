"""Pruebas del SQL con los datos mínimos de conftest.py."""

import psycopg
import pytest

from pallete import base_datos


def filas(conexion, consulta):
    return conexion.execute(consulta).fetchall()


def test_lee_cantidad_unidad_y_alimento(conexion, tablas):
    base_datos.construir(conexion, tablas)
    lineas = filas(conexion, """SELECT linea, alimento, gramos::float
                                FROM gold.receta_ingrediente ORDER BY linea""")
    assert lineas == [
        (1, "arroz", 200), (2, "aceite de oliva", 18), (4, "huevo", 110),
        (5, None, None), (6, "leche", None), (7, "cebolla", 75)]


def test_un_producto_es_una_fila_y_no_mezcla_etiquetas(conexion, tablas):
    base_datos.construir(conexion, tablas)
    assert filas(conexion, """SELECT nombre, energia_kcal::int, origen_nutricion,
                                     alergenos_declarados
                              FROM gold.producto ORDER BY nombre""") == [
        ("MARCA ARROZ", 350, "AESAN", None),
        ("MARCA GALLETA", 450, "Open Food Facts", ["gluten", "leche"])]


def test_una_receta_con_dudas_no_da_los_alergenos_por_revisados(conexion, tablas):
    base_datos.construir(conexion, tablas)
    assert filas(conexion, """SELECT alergenos_detectados, alergenos_revisados, apta_mvp
                              FROM gold.receta ORDER BY receta_id""") == [
        (["huevo", "leche"], False, True), (None, False, False)]


def test_repetir_la_carga_no_duplica(conexion, tablas):
    primera = base_datos.construir(conexion, tablas)
    assert base_datos.construir(conexion, tablas) == primera


def test_funciona_sin_open_food_facts(conexion, tablas):
    tablas["off_productos"].unlink()
    base_datos.construir(conexion, tablas)
    assert filas(conexion, "SELECT count(*), count(alergenos_declarados) FROM gold.producto") == [(2, 0)]


def test_un_error_conserva_la_version_anterior(conexion, tablas):
    base_datos.construir(conexion, tablas)
    with tablas["recetas"].open("a", encoding="utf-8") as fichero:
        fichero.write("1;Repetida;C;S;x;x;http://c;;;False\n")
    with pytest.raises(psycopg.errors.UniqueViolation):
        base_datos.construir(conexion, tablas)
    assert filas(conexion, "SELECT count(*) FROM gold.receta") == [(2,)]
