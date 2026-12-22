"""Genera la tabla BEDCA por 100 g de porción comestible desde el ZIP de CSV y XML."""

import argparse
from pathlib import Path
from zipfile import ZipFile

import pandas as pd


def preparar(archivo):
    with ZipFile(archivo) as zip_bedca:
        def leer(nombre):
            with zip_bedca.open(nombre) as entrada:
                return pd.read_csv(entrada, dtype=str, keep_default_na=False)

        catalogo = leer("alimentos.csv").set_index("f_id")
        valores = leer("valores.csv")

    if not catalogo.index.is_unique:
        raise ValueError("Identificadores de alimento repetidos.")
    columnas = {
        "FAT": "Grasa total (g/100 g de porción comestible)",
        "FASAT": "Grasas saturadas (g/100 g de porción comestible)",
        "CHO": "Hidratos de carbono (g/100 g de porción comestible)",
        "SUGAR": "Azúcares (g/100 g de porción comestible)",
        "PROT": "Proteínas (g/100 g de porción comestible)",
    }
    datos = valores[valores["eur_name"].isin(["ENERC", *columnas])].copy()
    if (datos.duplicated(["f_id", "eur_name"]).any()
            or not datos["f_id"].isin(catalogo.index).all()
            or not datos["moex"].eq("W").all()):
        raise ValueError("Revisar observaciones repetidas, alimentos o base de referencia.")
    datos["valor"] = pd.to_numeric(datos["best_location"].replace("", pd.NA), errors="raise")
    tabla = catalogo[["f_ori_name"]].rename(columns={"f_ori_name": "Alimento"})
    energia = datos[datos["eur_name"].eq("ENERC")].set_index("f_id")
    if not energia["v_unit"].isin(["kJ", "kcal"]).all():
        raise ValueError("Unidad energética no reconocida.")
    kj = energia["valor"].where(energia["v_unit"].eq("kJ"))
    kcal = energia["valor"].where(energia["v_unit"].eq("kcal"))
    tabla["Energía (kJ/100 g de porción comestible)"] = kj.fillna(kcal * 4.184)
    tabla["Energía (kcal/100 g de porción comestible)"] = kcal.fillna(kj / 4.184)
    for codigo, nombre in columnas.items():
        grupo = datos[datos["eur_name"].eq(codigo)].set_index("f_id")
        if not grupo["v_unit"].isin(["g", "mg"]).all():
            raise ValueError(f"Unidad no reconocida para {codigo}.")
        tabla[nombre] = grupo["valor"].where(grupo["v_unit"].eq("g"), grupo["valor"] / 1000)
    sodio = valores[valores["eur_name"].eq("NA")].set_index("f_id")
    if (not sodio.index.is_unique or not sodio.index.isin(catalogo.index).all()
            or not sodio["v_unit"].eq("mg").all()
            or not sodio["moex"].isin(["W", "WKG"]).all()):
        raise ValueError("Revisar identificadores, unidades o base del sodio.")
    mg = pd.to_numeric(sodio["best_location"].replace("", pd.NA), errors="raise")
    # W = por 100 g; WKG = por kg de porción comestible.
    mg_por_100g = mg.where(sodio["moex"].eq("W"), mg / 10)
    # Reglamento (UE) 1169/2011, anexo I, punto 11: sal = sodio × 2,5.
    tabla["Sal (g/100 g de porción comestible)"] = mg_por_100g / 1000 * 2.5
    tabla["Unidad de energía publicada"] = energia["v_unit"]
    tabla["ID BEDCA"] = tabla.index
    return tabla


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path, help="Palette_BEDCA_CSV_y_XML_originales.zip")
    parser.add_argument("salida", type=Path, help="CSV nuevo; no sobrescribe resultados")
    args = parser.parse_args()
    tabla = preparar(args.archivo)
    tabla.to_csv(args.salida, mode="x", sep=";", encoding="utf-8-sig", index=False)
