"""Contrato entre los datos y las pantallas: qué entra y qué sale de la API.

FastAPI rechaza lo que no encaja aquí y genera con ello la documentación de /docs.
"""

from typing import Literal

from pydantic import BaseModel, Field

Alergeno = Literal[
    "gluten", "crustaceos", "huevo", "pescado", "cacahuetes", "soja", "leche",
    "frutos secos", "apio", "mostaza", "sesamo", "sulfitos", "altramuces", "moluscos"]


class Producto(BaseModel):
    ean: str
    nombre: str
    marca: str | None
    alimento: str | None
    grupo: str | None
    energia_kcal: float | None
    grasa_g: float | None
    saturadas_g: float | None
    hidratos_g: float | None
    azucares_g: float | None
    proteinas_g: float | None
    sal_g: float | None
    nutriscore: str | None
    # None significa «no consta», nunca «no lleva».
    alergenos_declarados: list[str] | None


class Ingrediente(BaseModel):
    texto: str
    alimento: str | None
    grupo: str | None
    gramos_por_persona: float | None
    es_basico: bool


class RecetaResumen(BaseModel):
    receta_id: int
    titulo: str
    categoria: str
    minutos: int
    comensales: int
    kcal_racion: float | None
    alergenos_detectados: list[str] | None
    alergenos_revisados: bool


class Receta(RecetaResumen):
    grasa_racion_g: float | None
    saturadas_racion_g: float | None
    hidratos_racion_g: float | None
    azucares_racion_g: float | None
    proteinas_racion_g: float | None
    url: str
    pasos: list[str]
    ingredientes: list[Ingrediente]


class PeticionRecetas(BaseModel):
    """Lo que la persona tiene y necesita. Llega en cada petición y no se guarda."""

    alimentos: list[str] = Field(max_length=200)
    grupos: list[str] = Field(default=[], max_length=200)
    minutos: int | None = Field(default=None, gt=0)
    alergias: list[Alergeno] = []
    objetivo: Literal["ninguno", "variedad"] = "variedad"


class Propuesta(RecetaResumen):
    tengo: list[str]
    faltan: list[str]
    grupos_nuevos: list[str]
