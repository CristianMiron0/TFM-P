"""Ubicación de los ficheros de datos, siempre relativa a la raíz del repositorio."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
BRONZE = RAIZ / "data" / "bronze"
SILVER = RAIZ / "data" / "silver"
REGLAS = RAIZ / "data" / "reglas"
SQL = RAIZ / "sql"

# Originales (bronze): no se modifican nunca.
AESAN = BRONZE / "alimentos.xlsx"
RECETAS = BRONZE / "recipes.csv"
RECETAS_ABUELA = BRONZE / "recetasdelaabuela.csv"
CIQUAL = BRONZE / "ciqual_2020.xls"
OPEN_FOOD_FACTS = BRONZE / "en.openfoodfacts.org.products.csv.gz"
