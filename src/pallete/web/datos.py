"""De dónde lee la web: las tablas gold o, sin base de datos, un ejemplo inventado.

Las dos clases tienen los mismos métodos y devuelven lo mismo, así que el resto de la
aplicación no sabe cuál está usando.
"""

import json
import re
import unicodedata
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

EJEMPLO = Path(__file__).with_name("ejemplo.json")


def simplificar(texto):
    """Minúsculas y sin acentos, para que «plátano» y «PLATANO» coincidan."""
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    return "".join(letra for letra in descompuesto if not unicodedata.combining(letra))


def raices(texto):
    """Palabras de búsqueda sin el plural: el catálogo escribe «CEBOLLA», no «cebollas»."""
    return [re.sub(r"(?<=\w{3})e?s$", "", palabra) for palabra in simplificar(texto).split()]


def separar_pasos(texto):
    """El original pega los pasos: «1- Pela.2- Corta.». Busca 1-, 2-, 3-… en orden."""
    pasos, inicio, numero = [], 0, 1
    while marca := re.search(rf"(?<!\d){numero}-\s*", texto[inicio:]):
        pasos.append(texto[inicio:inicio + marca.start()])
        inicio += marca.end()
        numero += 1
    pasos.append(texto[inicio:])
    return [paso.strip() for paso in pasos if paso.strip()]


def es_compatible(receta, minutos, alergias):
    """Con una alergia solo valen las recetas cuyos ingredientes se reconocieron todos."""
    if minutos and receta["minutos"] > minutos:
        return False
    if not alergias:
        return True
    return (receta["alergenos_revisados"]
            and not set(alergias) & set(receta["alergenos_detectados"] or []))


class DatosEjemplo:
    es_ejemplo = True

    def __init__(self, fichero=EJEMPLO):
        contenido = json.loads(fichero.read_text(encoding="utf-8"))
        self._productos = contenido["productos"]
        self._recetas = contenido["recetas"]

    def buscar_productos(self, texto="", alimento=None, limite=20):
        palabras = raices(texto)
        return [p for p in self._productos
                if (alimento is None or p["alimento"] == alimento)
                and all(palabra in simplificar(p["nombre"]) for palabra in palabras)][:limite]

    def recetas_candidatas(self, alimentos, minutos=None, alergias=()):
        return [r for r in self._recetas
                if es_compatible(r, minutos, alergias)
                and any(i["alimento"] in alimentos for i in r["ingredientes"])]

    def receta(self, receta_id):
        for receta in self._recetas:
            if receta["receta_id"] == receta_id:
                return receta | {"pasos": separar_pasos(receta["pasos"])}
        return None


class DatosGold:
    es_ejemplo = False

    def __init__(self, direccion):
        self._direccion = direccion

    def _filas(self, consulta, parametros):
        with psycopg.connect(self._direccion, row_factory=dict_row, connect_timeout=5) as conexion:
            conexion.read_only = True
            return conexion.execute(consulta, parametros).fetchall()

    def buscar_productos(self, texto="", alimento=None, limite=20):
        # strpos busca el texto tal cual: «%» y «_» no son comodines, como sí lo son en LIKE.
        productos = self._filas("""
            SELECT p.*
            FROM gold.producto AS p
            CROSS JOIN LATERAL (
                SELECT translate(lower(p.nombre), 'áàéèíìóòúùüñç', 'aaeeiioouuunc') AS nombre,
                       translate(lower(p.alimento), 'áàéèíìóòúùüñç', 'aaeeiioouuunc') AS alimento
            ) AS simple
            WHERE (%(alimento)s::text IS NULL OR p.alimento = %(alimento)s)
              AND NOT EXISTS (
                  SELECT 1 FROM unnest(%(palabras)s::text[]) AS t(palabra)
                  WHERE strpos(simple.nombre, palabra) = 0)
            -- Primero los productos que son ese alimento: los huevos antes que la pasta al huevo.
            ORDER BY (SELECT bool_and(strpos(COALESCE(simple.alimento, ''), palabra) > 0)
                      FROM unnest(%(palabras)s::text[]) AS t(palabra)) DESC NULLS LAST,
                     length(p.nombre), p.ean
            LIMIT %(limite)s
            """, {"alimento": alimento, "palabras": raices(texto), "limite": limite})
        # AESAN escribe los nombres en mayúsculas, que cuestan más de leer.
        return [p | {"nombre": p["nombre"].capitalize()} for p in productos]

    def recetas_candidatas(self, alimentos, minutos=None, alergias=()):
        # La misma regla que es_compatible, pero aplicada por la base de datos.
        return self._filas("""
            SELECT r.receta_id, r.titulo, r.categoria, r.minutos, r.comensales, r.kcal_racion,
                   r.alergenos_detectados, r.alergenos_revisados, i.ingredientes
            FROM gold.receta AS r
            JOIN (
                SELECT receta_id, jsonb_agg(jsonb_build_object(
                           'texto', texto, 'alimento', alimento, 'grupo', grupo,
                           'es_basico', es_basico) ORDER BY linea) AS ingredientes
                FROM gold.receta_ingrediente
                GROUP BY receta_id
                HAVING bool_or(alimento = ANY (%(alimentos)s))
            ) AS i USING (receta_id)
            WHERE r.apta_mvp
              AND (%(minutos)s::int IS NULL OR r.minutos <= %(minutos)s)
              AND (cardinality(%(alergias)s::text[]) = 0
                   OR (r.alergenos_revisados
                       AND NOT COALESCE(r.alergenos_detectados, '{}') && %(alergias)s::text[]))
            """, {"alimentos": list(alimentos), "minutos": minutos, "alergias": list(alergias)})

    def receta(self, receta_id):
        filas = self._filas(
            "SELECT * FROM gold.receta WHERE receta_id = %s AND apta_mvp", [receta_id])
        if not filas:
            return None
        ingredientes = self._filas("""
            SELECT texto, alimento, grupo, gramos_por_persona, es_basico
            FROM gold.receta_ingrediente WHERE receta_id = %s ORDER BY linea
            """, [receta_id])
        return filas[0] | {
            "pasos": separar_pasos(filas[0]["pasos"]), "ingredientes": ingredientes}
