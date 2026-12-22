"""Base de datos mínima e inventada que comparten las pruebas.

Las pruebas borran y reconstruyen los esquemas, así que exigen una base aparte: se indica
en DATABASE_URL_PRUEBAS, dentro de .env. Sin esa variable, no se ejecutan.
"""

import os

import psycopg
import pytest
from dotenv import load_dotenv

from pallete import base_datos, rutas

load_dotenv(rutas.RAIZ / ".env")
DIRECCION = os.environ.get("DATABASE_URL_PRUEBAS")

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
    "ciqual_alimentos": [
        "codigo;nombre;grupo;energia_kcal;grasa_g;saturadas_g;hidratos_g;azucares_g;"
        "proteinas_g;fibra_g;alcohol_g;energia_calculada"],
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
def direccion():
    if not DIRECCION:
        pytest.skip("falta DATABASE_URL_PRUEBAS")
    return DIRECCION


@pytest.fixture
def conexion(direccion):
    with psycopg.connect(direccion, autocommit=True) as abierta:
        yield abierta


@pytest.fixture
def tablas(tmp_path):
    for nombre, filas in CSV.items():
        (tmp_path / f"{nombre}.csv").write_text("\n".join(filas) + "\n", encoding="utf-8")
    return base_datos.TABLAS | {nombre: tmp_path / f"{nombre}.csv" for nombre in CSV}
