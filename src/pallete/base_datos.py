"""Carga los CSV de data/silver/ en PostgreSQL y construye las tablas gold.

Uso: python -m pallete.base_datos
Python solo coordina: las transformaciones están en sql/. Todo ocurre en una única
transacción, así que un error deja la base como estaba.
"""

import os
import sys

import psycopg
from dotenv import load_dotenv

from pallete import rutas

TABLAS = {
    "aesan_productos": rutas.SILVER / "aesan_productos.csv",
    "off_productos": rutas.SILVER / "off_productos.csv",
    "ciqual_alimentos": rutas.SILVER / "ciqual_alimentos.csv",
    "recetas": rutas.SILVER / "recetas.csv",
    "receta_lineas": rutas.SILVER / "receta_lineas.csv",
    "reglas_alimentos": rutas.REGLAS / "alimentos.csv",
    "reglas_categorias": rutas.REGLAS / "categorias.csv",
    "reglas_unidades": rutas.REGLAS / "unidades.csv",
    "reglas_alergenos": rutas.REGLAS / "alergenos.csv",
}
# Sin Open Food Facts, los productos no tienen alérgenos ni Nutri-Score. Sin CIQUAL, la
# nutrición de los alimentos sale solo de los productos. Lo demás funciona igual.
OPCIONALES = {"off_productos", "ciqual_alimentos"}


def ejecutar(conexion, nombre):
    conexion.execute((rutas.SQL / nombre).read_text(encoding="utf-8"))


def copiar(conexion, tabla, fichero):
    """COPY es la carga masiva de PostgreSQL: mucho más rápida que un INSERT por fila."""
    orden = f"COPY silver.{tabla} FROM STDIN (FORMAT csv, HEADER match, DELIMITER ';')"
    with conexion.cursor() as cursor:
        with fichero.open("rb") as origen, cursor.copy(orden) as copia:
            while bloque := origen.read(1 << 20):
                copia.write(bloque)
        return cursor.rowcount


def construir(conexion, tablas=TABLAS):
    """Reconstruye la base entera y devuelve la validación y la cobertura."""
    with conexion.transaction():
        ejecutar(conexion, "01_crear_tablas.sql")
        for tabla, fichero in tablas.items():
            if tabla in OPCIONALES and not fichero.exists():
                print(f"  {tabla}: omitida, falta {fichero.name}")
                continue
            print(f"  {tabla}: {copiar(conexion, tabla, fichero)} filas")
        for nombre in ("02_generar_modelo.sql", "03_generar_gold.sql", "04_validar_gold.sql"):
            ejecutar(conexion, nombre)
        validacion = conexion.execute(
            "SELECT comprobacion, errores, correcta FROM gold.validacion").fetchall()
        fallos = [f"{nombre}: {errores}" for nombre, errores, correcta in validacion
                  if not correcta]
        if fallos:
            raise ValueError("Comprobaciones fallidas: " + "; ".join(fallos))
        cobertura = conexion.execute(
            "SELECT medida, filas, total, porcentaje FROM gold.cobertura").fetchall()
    return validacion, cobertura


def main():
    load_dotenv(rutas.RAIZ / ".env")
    direccion = os.environ.get("DATABASE_URL")
    if not direccion:
        sys.exit("Falta DATABASE_URL. Copia .env.example como .env y revisa sus valores.")

    print("Carga en PostgreSQL")
    with psycopg.connect(direccion) as conexion:
        validacion, cobertura = construir(conexion)
    print(f"Comprobaciones correctas: {len(validacion)} de {len(validacion)}")
    print("Cobertura")
    for medida, filas, total, porcentaje in cobertura:
        print(f"  {medida}: {filas} de {total} ({porcentaje} %)")


if __name__ == "__main__":
    main()
