"""Genera los CSV de data/silver/ a partir de los originales de data/bronze/.

Uso: python -m pallete.silver
Cada ejecución reconstruye los ficheros completos, así que repetirla no duplica filas.
"""

from pallete import rutas
from pallete.silver_ciqual import leer_ciqual, limpiar_ciqual
from pallete.silver_productos import (
    leer_aesan, leer_open_food_facts, limpiar_aesan, limpiar_open_food_facts)
from pallete.silver_recetas import leer_recetas, limpiar_recetas


def guardar(tabla, nombre):
    rutas.SILVER.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(rutas.SILVER / nombre, sep=";", index=False, encoding="utf-8")
    print(f"  {nombre}: {len(tabla)} filas y {tabla.shape[1]} columnas")


def main():
    print("AESAN")
    aesan = limpiar_aesan(leer_aesan())
    guardar(aesan, "aesan_productos.csv")
    print(f"  con los ocho nutrientes: {aesan['nutricion_completa'].sum()}")

    print("CIQUAL")
    if rutas.CIQUAL.exists():
        ciqual = limpiar_ciqual(leer_ciqual())
        guardar(ciqual, "ciqual_alimentos.csv")
        print(f"  con energía calculada a partir de sus componentes: {ciqual['energia_calculada'].sum()}")
    else:
        print("  omitido: falta el original (python -m pallete.descargar ciqual)")

    print("Recetas")
    recetas, lineas = limpiar_recetas(*leer_recetas())
    guardar(recetas, "recetas.csv")
    guardar(lineas, "receta_lineas.csv")
    con_ambos = recetas["minutos"].notna() & recetas["comensales"].notna()
    print(f"  con tiempo y comensales: {con_ambos.sum()}")

    print("Open Food Facts")
    if not rutas.OPEN_FOOD_FACTS.exists():
        print("  omitido: falta el original (python -m pallete.descargar open_food_facts)")
        return
    productos, recuentos = limpiar_open_food_facts(leer_open_food_facts())
    for paso, cantidad in recuentos.items():
        print(f"  {paso}: {cantidad}")
    guardar(productos, "off_productos.csv")
    print(f"  con alérgenos declarados: {productos['alergenos'].notna().sum()}")
    print(f"  también en AESAN: {productos['ean'].isin(aesan['ean']).sum()}")


if __name__ == "__main__":
    main()
