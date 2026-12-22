"""La API debe comportarse igual con los datos de ejemplo y con la base de datos."""

import pytest
from fastapi.testclient import TestClient

from pallete import base_datos
from pallete.web.app import app, obtener_datos
from pallete.web.datos import DatosEjemplo, DatosGold, separar_pasos
from pallete.web.recomendar import proponer


def cliente_con(datos):
    app.dependency_overrides[obtener_datos] = lambda: datos
    return TestClient(app)


@pytest.fixture
def ejemplo():
    yield cliente_con(DatosEjemplo())
    app.dependency_overrides.clear()


@pytest.fixture
def gold(direccion, conexion, tablas):
    base_datos.construir(conexion, tablas)
    yield cliente_con(DatosGold(direccion))
    app.dependency_overrides.clear()


def titulos(cliente, **peticion):
    respuesta = cliente.post("/api/recetas", json=peticion)
    assert respuesta.status_code == 200
    return {receta["titulo"] for receta in respuesta.json()}


def ingrediente(alimento, grupo, es_basico=False):
    return {"texto": alimento, "alimento": alimento, "grupo": grupo, "es_basico": es_basico}


def receta(receta_id, *ingredientes):
    return {"receta_id": receta_id, "minutos": 10, "ingredientes": list(ingredientes)}


def test_lo_basico_no_falta_y_un_alimento_repetido_cuenta_una_vez():
    [propuesta] = proponer([receta(
        1, ingrediente("arroz", "cereal"), ingrediente("huevo", "huevo"),
        ingrediente("huevo", "huevo"), ingrediente("sal", "basico", True))], ["arroz"])
    assert (propuesta["tengo"], propuesta["faltan"]) == (["arroz"], ["huevo"])


def test_el_objetivo_cambia_el_orden_pero_no_las_recetas():
    recetas = [
        receta(1, ingrediente("arroz", "cereal"), ingrediente("pasta", "cereal")),
        receta(2, ingrediente("arroz", "cereal"), ingrediente("huevo", "huevo"))]
    orden = {objetivo: [r["receta_id"] for r in proponer(recetas, ["arroz"], objetivo)]
             for objetivo in ("ninguno", "variedad")}
    assert orden == {"ninguno": [1, 2], "variedad": [2, 1]}


def test_un_grupo_que_ya_esta_en_la_cesta_no_es_nuevo():
    recetas = [receta(1, ingrediente("arroz", "cereal"), ingrediente("queso", "lacteo"))]
    assert proponer(recetas, ["arroz"])[0]["grupos_nuevos"] == ["lacteo"]
    assert proponer(recetas, ["arroz"], grupos=["lacteo"])[0]["grupos_nuevos"] == []


def test_separar_pasos_no_corta_en_otros_numeros():
    assert separar_pasos("1- Mezcla a velocidad 8.2- Hornea 10-12 minutos.") == [
        "Mezcla a velocidad 8.", "Hornea 10-12 minutos."]


def test_con_alergia_no_propone_recetas_con_ese_alergeno_ni_sin_revisar(ejemplo):
    alimentos = ["huevo", "lenteja cocida", "garbanzo cocido"]
    assert "Ensalada de lentejas" in titulos(ejemplo, alimentos=alimentos)
    assert titulos(ejemplo, alimentos=alimentos, alergias=["huevo"]) == {"Garbanzos a la marinera"}


def test_respeta_el_tiempo(ejemplo):
    assert titulos(ejemplo, alimentos=["huevo"], minutos=20) == {"Garbanzos salteados con huevo"}


def test_rechaza_una_alergia_desconocida(ejemplo):
    # Ignorarla sería peligroso: la persona creería que se ha tenido en cuenta.
    respuesta = ejemplo.post("/api/recetas", json={"alimentos": ["huevo"], "alergias": ["uevo"]})
    assert respuesta.status_code == 422


def test_busca_en_plural_y_sin_acentos(ejemplo):
    productos = ejemplo.get("/api/productos", params={"texto": "platanos"}).json()
    assert [p["nombre"] for p in productos] == ["Plátanos"]


@pytest.mark.parametrize("ruta", ["/", "/cesta", "/recetas", "/recetas/1", "/semana"])
def test_las_pantallas_avisan_de_que_los_datos_son_inventados(ejemplo, ruta):
    respuesta = ejemplo.get(ruta)
    assert respuesta.status_code == 200 and "datos inventados" in respuesta.text


def test_receta_inexistente(ejemplo):
    assert ejemplo.get("/api/recetas/999").status_code == 404


def test_gold_cumple_el_mismo_contrato(gold):
    [arroz] = gold.get("/api/productos", params={"texto": "arroz"}).json()
    assert (arroz["nombre"], arroz["alergenos_declarados"]) == ("Marca arroz", None)
    [propuesta] = gold.post("/api/recetas", json={"alimentos": ["arroz"]}).json()
    assert propuesta["tengo"] == ["arroz"] and "leche" in propuesta["faltan"]
    assert len(gold.get("/api/recetas/1").json()["ingredientes"]) == 6


def test_gold_con_alergia_exige_recetas_revisadas(gold):
    # «1 polvo misterioso» no se reconoce: con cualquier alergia, la receta se descarta.
    assert titulos(gold, alimentos=["arroz"], alergias=["apio"]) == set()
    assert titulos(gold, alimentos=["arroz"], minutos=10) == set()


def test_gold_busca_los_comodines_como_texto(gold):
    assert gold.get("/api/productos", params={"texto": "%"}).json() == []


def test_sin_base_de_datos_avisa_en_vez_de_mostrar_el_ejemplo():
    cliente = cliente_con(DatosGold("postgresql://nadie@localhost:1/nada"))
    respuesta = cliente.get("/api/productos")
    app.dependency_overrides.clear()
    assert respuesta.status_code == 503
