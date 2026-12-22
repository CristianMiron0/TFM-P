"""Pruebas del SQL con datos mínimos inventados.

Borran y reconstruyen los esquemas, así que exigen una base aparte: se indica en
DATABASE_URL_PRUEBAS, dentro de .env. Sin esa variable, no se ejecutan.
"""

import os

import psycopg
import pytest
from dotenv import load_dotenv

from pallete import base_datos, rutas

load_dotenv(rutas.RAIZ / ".env")
DIRECCION = os.environ.get("DATABASE_URL_PRUEBAS")
pytestmark = pytest.mark.skipif(not DIRECCION, reason="falta DATABASE_URL_PRUEBAS")

EAN_ARROZ, EAN_SIN_DATOS = "8410100061009", "5000159532921"
NUTRIENTES = "energia_kj;energia_kcal;grasa_g;saturadas_g;hidratos_g;azucares_g;proteinas_g;sal_g"
CSV = {
    "aesan_productos": [
        "ean;nombre;marca;denominacion_legal;ingredientes;categoria;subcategoria;"
        f"{NUTRIENTES};nutricion_completa",
        f"{EAN_ARROZ};MARCA ARROZ;MARCA;ARROZ;;C;S;1500;350;1;0.2;78;0;7;0;True",
        f"{EAN_SIN_DATOS};MARCA GALLETA;MARCA;GALLETA;;C;S;;;;;;;;;False"],
    "off_productos": [
        "ean;nombre;marca;cantidad;categoria;ingredientes;alergenos;trazas;nutriscore;"
        f"{NUTRIENTES};nutricion_completa",
        f"{EAN_ARROZ};Arroz;;;;;;;a;1;300;1;0;1;0;1;0;True",
        f"{EAN_SIN_DATOS};Galleta;;;;;milk,gluten,kiwi;;d;1900;450;15;5;70;20;7;1;True"],
    "recetas": [
        "receta_id;titulo;categoria;subcategoria;ingredientes_texto;pasos;url;minutos;"
        "comensales;ingredientes_separados",
        "1;Arroz con huevo;C;S;x;x;http://a;20;2;True",
        "2;Sin ingredientes;C;S;x;x;http://b;;;False"],
    "receta_lineas": [
        "receta_id;linea;texto",
        "1;1;200 gr. de Arroz (redondo)",
        "1;2;1½ cucharadas soperas de aceite de oliva",
        "1;3;Para el relleno",
        "1;4;2 huevos medianos",
        "1;5;1 polvo misterioso",
        "1;6;500 litros de leche",
        "1;7;Media cebolla picada"],
}


@pytest.fixture
def conexion():
    with psycopg.connect(DIRECCION, autocommit=True) as abierta:
        yield abierta


@pytest.fixture
def tablas(tmp_path):
    for nombre, filas in CSV.items():
        (tmp_path / f"{nombre}.csv").write_text("\n".join(filas) + "\n", encoding="utf-8")
    return base_datos.TABLAS | {nombre: tmp_path / f"{nombre}.csv" for nombre in CSV}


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
