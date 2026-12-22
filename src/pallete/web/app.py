"""Servidor de Pallete.

Uso: python -m uvicorn pallete.web.app:app --reload
La API devuelve JSON y no guarda nada de la persona: una aplicación móvil podría usarla igual.
"""

import os
from pathlib import Path
from typing import Annotated

import psycopg
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from pallete import rutas
from pallete.web.datos import DatosEjemplo, DatosGold
from pallete.web.modelos import PeticionRecetas, Producto, Propuesta, Receta
from pallete.web.recomendar import proponer

CARPETA = Path(__file__).parent
load_dotenv(rutas.RAIZ / ".env")

app = FastAPI(title="Pallete")
app.mount("/static", StaticFiles(directory=CARPETA / "static"), name="static")
plantillas = Jinja2Templates(directory=CARPETA / "plantillas")


def obtener_datos():
    """Usa gold si hay una base configurada; si no, los datos de ejemplo."""
    direccion = os.environ.get("DATABASE_URL")
    return DatosGold(direccion) if direccion else DatosEjemplo()


Datos = Annotated[DatosEjemplo | DatosGold, Depends(obtener_datos)]


@app.exception_handler(psycopg.OperationalError)
def base_no_disponible(peticion: Request, error: psycopg.OperationalError):
    # No se cambia a los datos de ejemplo en silencio: parecerían reales.
    return JSONResponse(status_code=503, content={
        "detail": "No se puede consultar la base de datos. Comprueba que está arrancada."})


# ------------------------------------------------------------ API
@app.get("/api/productos", response_model=list[Producto])
def buscar_productos(
        datos: Datos,
        texto: Annotated[str, Query(max_length=80)] = "",
        alimento: Annotated[str | None, Query(max_length=80)] = None,
        limite: Annotated[int, Query(ge=1, le=50)] = 12):
    return datos.buscar_productos(texto, alimento, limite)


# Es POST aunque solo consulte: así las alergias viajan en el cuerpo y no en la dirección,
# que suele quedar escrita en registros e historiales.
@app.post("/api/recetas", response_model=list[Propuesta])
def proponer_recetas(peticion: PeticionRecetas, datos: Datos):
    candidatas = datos.recetas_candidatas(
        peticion.alimentos, peticion.minutos, peticion.alergias)
    return proponer(candidatas, peticion.alimentos, peticion.objetivo, peticion.grupos)


@app.get("/api/recetas/{receta_id}", response_model=Receta)
def ver_receta(receta_id: int, datos: Datos):
    receta = datos.receta(receta_id)
    if receta is None:
        raise HTTPException(status_code=404, detail="No tenemos esa receta.")
    return receta


# ------------------------------------------------------------ pantallas
PANTALLAS = {
    "/": "inicio", "/cesta": "cesta", "/recetas": "recetas", "/semana": "semana"}


def pintar(peticion, datos, pantalla, **valores):
    return plantillas.TemplateResponse(
        peticion, f"{pantalla}.html",
        {"pantalla": pantalla, "es_ejemplo": datos.es_ejemplo} | valores)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
@app.get("/cesta", response_class=HTMLResponse, include_in_schema=False)
@app.get("/recetas", response_class=HTMLResponse, include_in_schema=False)
@app.get("/semana", response_class=HTMLResponse, include_in_schema=False)
def pantalla(request: Request, datos: Datos):
    return pintar(request, datos, PANTALLAS[request.url.path])


@app.get("/recetas/{receta_id}", response_class=HTMLResponse, include_in_schema=False)
def pantalla_receta(request: Request, receta_id: int, datos: Datos):
    return pintar(request, datos, "receta", receta_id=receta_id)
