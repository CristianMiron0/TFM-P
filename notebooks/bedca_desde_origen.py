"""Prueba: python bedca_desde_origen.py
Descarga completa: python bedca_desde_origen.py --completo
Comparar con el ZIP anterior: python bedca_desde_origen.py --comparar Palette_BEDCA_CSV_y_XML_originales.zip
No necesita librerías adicionales.
"""
import argparse
import csv
import hashlib
import time
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from zipfile import ZipFile

BASE = "https://www.bedca.net/bdpub/"
URL = BASE + "procquery.php"
FOOD = "f_id f_ori_name langual f_eng_name f_origen edible_portion".split()
COMP = "cg_id c_id c_ori_name c_eng_name eur_name c_com_esp c_com_ing glos_esp glos_ing".split()
VAL = "f_id f_ori_name langual f_eng_name c_ori_name best_location v_unit moex f_origen".split()

def consulta(nivel, campos, filtros, ordenar_por, sentido):
    # Reproduce el formato que usa la consulta pública de BEDCA.
    raiz = ET.Element("foodquery")
    ET.SubElement(raiz, "type", level=nivel)
    seleccion = ET.SubElement(raiz, "selection")
    for campo in campos:
        ET.SubElement(seleccion, "atribute", name=campo)
    for campo, valor in filtros:
        condicion = ET.SubElement(raiz, "condition")
        ET.SubElement(ET.SubElement(condicion, "cond1"), "atribute1", name=campo)
        ET.SubElement(condicion, "relation", type="EQUAL")
        ET.SubElement(condicion, "cond3").text = valor
    ET.SubElement(ET.SubElement(raiz, "order", ordtype=sentido), "atribute3", name=ordenar_por)
    peticion = Request(URL, data=ET.tostring(raiz, encoding="utf-8", xml_declaration=True),
                       headers={"Content-Type": "text/xml", "Referer": BASE}, method="POST")
    # Consultas secuenciales, con pausa. Ante un error HTTP, se detiene.
    time.sleep(2.5)
    with urlopen(peticion, timeout=30) as respuesta:
        if respuesta.geturl() != URL:
            raise RuntimeError(f"Redirección inesperada: {respuesta.geturl()}")
        return respuesta.read()

def filas(xml):
    raiz = ET.fromstring(xml)
    if raiz.tag != "foodresponse" or any(n.tag != "food" for n in raiz):
        raise ValueError("BEDCA no devolvió el XML esperado.")
    return [{campo.tag: campo.text or "" for campo in n} for n in raiz]

def csv_guardar(ruta, columnas, registros):
    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        salida = csv.DictWriter(archivo, fieldnames=columnas)
        salida.writeheader()
        salida.writerows(registros)

def main():
    parser = argparse.ArgumentParser(description="Consulta directa de BEDCA.")
    parser.add_argument("--completo", action="store_true")
    parser.add_argument("--comparar", type=Path, help="ZIP anterior, opcional")
    args = parser.parse_args()
    carpeta = Path("bedca_directo" if args.completo else "bedca_prueba")
    originales = carpeta / "original_xml"
    originales.mkdir(parents=True, exist_ok=True)
    def guardar(nombre, *parametros):
        ruta = originales / nombre
        # En la prueba se vuelve a consultar siempre; la descarga grande se puede reanudar.
        xml = ruta.read_bytes() if args.completo and ruta.exists() else consulta(*parametros)
        datos = filas(xml)
        ruta.write_bytes(xml)
        print(f"{nombre}: {len(datos)} filas", flush=True)
        return xml, datos

    fuente = [("f_origen", "BEDCA")]
    xml_a, alimentos = guardar("alimentos.xml", "1", FOOD, fuente, "f_ori_name", "ASC")
    if not alimentos:
        raise ValueError("El catálogo llegó vacío.")
    csv_guardar(carpeta / "alimentos.csv", FOOD, alimentos)
    if args.completo:
        _, componentes = guardar("componentes.xml", "3h", COMP, [("publico", "1")], "cg_id", "ASC")
        if not componentes:
            raise ValueError("El catálogo de componentes llegó vacío.")
        csv_guardar(carpeta / "componentes.csv", COMP, componentes)
    else:
        componentes = [{"c_id": "409"}]  # Energía total.
    todos = []
    for componente in componentes:
        cid = componente["c_id"]
        xml_v, valores = guardar(f"nutriente_{cid}.xml", "1a", VAL, [("c_id", cid)] + fuente,
                                 "best_location", "DESC")
        todos.extend({"c_id": cid, **v} for v in valores)
        if cid == "409":
            for v in valores:
                if v["f_id"] == "2216":
                    print(f"Comprobación: {v['f_ori_name']} (ID 2216), "
                          f"{v['best_location']} {v['v_unit']}", flush=True)
            if args.comparar:
                for nombre, xml in [("alimentos.xml", xml_a), ("nutriente_409.xml", xml_v)]:
                    with ZipFile(args.comparar) as zip_anterior:
                        anterior = zip_anterior.read("original_xml/" + nombre)
                    if xml == anterior:
                        print(f'{nombre}: IDÉNTICO byte a byte')
                    elif Counter(tuple(sorted(r.items())) for r in filas(xml)) == Counter(tuple(sorted(r.items())) for r in filas(anterior)):
                        print(f'{nombre}: MISMAS FILAS Y VALORES; distinto orden o formato XML')
                    else:
                        print(f'{nombre}: HAY DIFERENCIAS EN LOS DATOS')
                    print(f"  SHA-256 directo:  {hashlib.sha256(xml).hexdigest()}")
                    print(f"  SHA-256 del ZIP:  {hashlib.sha256(anterior).hexdigest()}")
    csv_guardar(carpeta / "valores.csv", ["c_id"] + VAL, todos)
    print(f"Total: {len(alimentos)} alimentos, {len(todos)} registros de valores.")
    print("Las unidades originales no se convierten; un dato ausente no equivale a cero.")

if __name__ == "__main__":
    main()
