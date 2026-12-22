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


@pytest.mark.parametrize("texto, alimento, gramos", [
    ("2 latas de leche condensada", "leche condensada", 760),
    # Con muchos envases, lo normal es que sean individuales: no se estima.
    ("15 paquetes de galletas", "galleta", None),
    ("2 tazas de harina", "harina de trigo", 280),
    ("2 tazas de leche", "leche", 400),
    # El peso escrito manda sobre el estimado, y es el de toda la línea salvo que diga «cada».
    ("1 lata de tomate (500 gr)", "tomate", 500),
    ("2 latas de tomate (de 300 gr cada una)", "tomate", 600),
    ("1 pieza de lomo de cerdo (1,5 kg aprox)", "cerdo", 1500),
    ("300 gramos de arroz (150 g de cada tipo)", "arroz", 300),
])
def test_peso_de_envases_tazas_y_parentesis(conexion, tablas, texto, alimento, gramos):
    with tablas["receta_lineas"].open("a", encoding="utf-8") as fichero:
        fichero.write(f"1;8;{texto}\n")
    base_datos.construir(conexion, tablas)
    assert filas(conexion, """SELECT alimento, gramos::float FROM gold.receta_ingrediente
                              WHERE linea = 8""") == [(alimento, gramos)]


def test_sin_el_ingrediente_que_mas_pesa_no_hay_nutricion(conexion, tablas):
    # Cinco líneas de arroz y una carne desconocida: el 83 % de los ingredientes, medio peso.
    with tablas["aesan_productos"].open("a", encoding="utf-8") as fichero:
        for numero in range(3):
            fichero.write(f"{8000000000000 + numero};ARROZ;;ARROZ;;C;S;1500;350;1;0.2;78;0;7;0;True\n")
    with tablas["receta_lineas"].open("a", encoding="utf-8") as fichero:
        for receta, gramos in ((2, 500), (3, 50)):
            fichero.writelines(f"{receta};{linea};100 g de arroz\n" for linea in range(1, 6))
            fichero.write(f"{receta};6;{gramos} g de carne misteriosa\n")
    with tablas["recetas"].open("a", encoding="utf-8") as fichero:
        fichero.write("3;Con poca carne;C;S;x;x;http://c;20;5;True\n")
    texto = tablas["recetas"].read_text(encoding="utf-8")
    tablas["recetas"].write_text(texto.replace("http://b;;", "http://b;20;5"), encoding="utf-8")
    base_datos.construir(conexion, tablas)
    assert filas(conexion, """SELECT receta_id, cobertura_nutricion::float, kcal_racion::int
                              FROM gold.receta WHERE receta_id > 1 ORDER BY 1""") == [
        (2, 0.83, None), (3, 0.83, 350)]


def test_ciqual_manda_sobre_la_mediana_y_es_opcional(conexion, tablas):
    with tablas["aesan_productos"].open("a", encoding="utf-8") as fichero:
        for numero in range(3):
            fichero.write(f"{8000000000000 + numero};ARROZ;;ARROZ;;C;S;1500;350;1;0.2;78;0;7;0;True\n")
    consulta = """SELECT fuente, energia_kcal::int, productos::int FROM modelo.alimento_nutricion
                  JOIN modelo.alimento USING (alimento_id) WHERE nombre = 'arroz'"""
    codigos = {fila.split(";")[0]: fila.split(";")[7] for fila in
               tablas["reglas_alimentos"].read_text(encoding="utf-8").splitlines()[1:]}
    with tablas["ciqual_alimentos"].open("a", encoding="utf-8") as fichero:
        for codigo in sorted(set(codigos.values()) - {""}):
            energia = 111 if codigo == codigos["arroz"] else 5
            fichero.write(f"{codigo};Nombre;g;{energia};1;0;20;0;2;1;0;False\n")
    base_datos.construir(conexion, tablas)
    assert filas(conexion, consulta) == [("CIQUAL", 111, None)]

    tablas["ciqual_alimentos"].unlink()
    base_datos.construir(conexion, tablas)
    assert filas(conexion, consulta) == [("AESAN", 350, 4)]


def test_un_codigo_de_ciqual_equivocado_detiene_la_carga(conexion, tablas):
    with tablas["ciqual_alimentos"].open("a", encoding="utf-8") as fichero:
        fichero.write("1;Otro;g;5;1;0;20;0;2;1;0;False\n")
    with pytest.raises(ValueError, match="CIQUAL"):
        base_datos.construir(conexion, tablas)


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


def test_el_grupo_sale_del_alimento_o_de_la_seccion(conexion, tablas):
    productos = [
        # nombre, denominación legal, sección, y después alimento, grupo y origen esperados
        ("YOGUR DE LIMON", "YOGUR SABOR A LIMÓN", "Yogures (con sabores, líquido, con frutas, "
         "azucarados, naturales, griego)", None, "lacteo", "categoría"),
        ("YOGUR VEGETAL", "ESPECIALIDAD DE SOJA", "Yogures (con sabores, líquido, con frutas, "
         "azucarados, naturales, griego)", None, None, None),
        ("LECHE", "SALCHICHAS CON LECHE", "Productos cárnicos cocidos", None, "carne", "categoría"),
        ("SALCHICHA", "PREPARADO VEGETAL", "Alternativa vegetal", None, None, None),
        ("BOTE", "GARBANZOS", "Legumbres cocidas", "garbanzo cocido", "legumbre", "alimento"),
        ("BOLSA", "GARBANZOS", "Legumbres secas", "garbanzo seco", "legumbre", "alimento"),
        ("CHIPIRON", "CHIPIRONES EN TINTA", "Conservas de pescado", None, "marisco", "categoría"),
    ]
    with tablas["aesan_productos"].open("a", encoding="utf-8") as fichero:
        for numero, (nombre, denominacion, seccion, *_) in enumerate(productos):
            fichero.write(f"{8000000000000 + numero};{nombre};;{denominacion};;C;{seccion};"
                          ";;;;;;;;False\n")
    base_datos.construir(conexion, tablas)
    assert filas(conexion, """SELECT nombre, alimento, grupo, origen_grupo FROM gold.producto
                              WHERE ean LIKE '80000%' ORDER BY ean""") == [
        (nombre, *esperado) for nombre, _, _, *esperado in productos]
