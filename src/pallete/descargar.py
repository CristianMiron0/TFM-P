"""Descarga los originales públicos en data/bronze/.

Uso:
    python -m pallete.descargar                     AESAN, CIQUAL y las dos fuentes de recetas
    python -m pallete.descargar open_food_facts     solo Open Food Facts (unos 1,6 GB)

BEDCA no está aquí porque su redistribución no está acreditada (ver data/README.md).
"""

import shutil
import sys
from urllib.request import Request, urlopen

from pallete import rutas

FUENTES = {
    "aesan": (
        "https://www.aesan.gob.es/va/dam/jcr:5f9691b8-10dc-4c23-9963-9b4e829308eb/BasedatosWeb.xlsx",
        rutas.AESAN,
    ),
    "recetas": (
        "https://zenodo.org/api/records/4681803/files/recipes.csv/content",
        rutas.RECETAS,
    ),
    "recetas_abuela": (
        "https://huggingface.co/datasets/somosnlp/RecetasDeLaAbuela/resolve/main/recetasdelaabuela.csv",
        rutas.RECETAS_ABUELA,
    ),
    "ciqual": (
        "https://zenodo.org/api/records/4770202/files/Table%20Ciqual%202020_ENG_2020%2007%2007.xls/content",
        rutas.CIQUAL,
    ),
    "open_food_facts": (
        "https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz",
        rutas.OPEN_FOOD_FACTS,
    ),
}
POR_DEFECTO = ["aesan", "ciqual", "recetas", "recetas_abuela"]


def descargar(nombre):
    url, destino = FUENTES[nombre]
    if destino.exists():
        print(f"{nombre}: ya existe {destino.name}, no se vuelve a descargar")
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    # Se escribe en un fichero temporal: si la descarga se corta, no queda un original a medias.
    temporal = destino.with_name(destino.name + ".parcial")
    with urlopen(Request(url, headers={"User-Agent": "pallete-tfm"})) as origen:
        with open(temporal, "wb") as salida:
            shutil.copyfileobj(origen, salida)
        esperado = origen.headers.get("Content-Length")
    if esperado and temporal.stat().st_size != int(esperado):
        raise OSError(f"{nombre}: descarga incompleta, vuelve a ejecutarla")
    temporal.replace(destino)
    print(f"{nombre}: guardado en {destino.name}")


if __name__ == "__main__":
    pedidas = sys.argv[1:] or POR_DEFECTO
    desconocidas = set(pedidas) - set(FUENTES)
    if desconocidas:
        sys.exit(f"Fuentes desconocidas: {sorted(desconocidas)}. Opciones: {list(FUENTES)}")
    for pedida in pedidas:
        descargar(pedida)
