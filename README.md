# Pallete

Aplicación web que acompaña la compra online: explica qué aporta la cesta y propone recetas según el tiempo, los comensales, las alergias y el objetivo de cada persona. TFM del Máster en Data Science e IA de Evolve.

**Estado:** actividades 0 y 1 entregadas; datos preparados para la actividad 2 (SQL).

## Equipo

| Nombre | GitHub |
|---|---|
| Nerea Martin Garrido | nereamartingarrido-DATA |
| Cristian Miron | CristianMiron0 |
| Miquel Alejo Garcia | MiquelAlejoG |
| Aida Lorenzo de la Torre | aida-lorenzo |
| Olivia Prada Chamorro | oliviapradachamorro-ops |

## Documentos

- [Qué es Pallete y qué incluye la primera versión](docs/proyecto.md)
- [Decisiones y cambios](docs/decisiones.md)
- [Datos: fuentes, condiciones de uso y cómo generarlos](data/README.md)

| Actividad | Entrega | Código |
|---|---|---|
| 0. Ideas | [00_ideas.md](docs/entregas/00_ideas.md) | |
| 1. Python | [01_python.md](docs/entregas/01_python.md) | [AESAN](notebooks/Alimentos_cesta-1.ipynb) · [recetas](notebooks/recetas_cesta.ipynb) · [Open Food Facts](notebooks/openFoodFacts.ipynb) · [BEDCA](notebooks/alimentos_bedca.ipynb) · [limpieza para SQL](src/pallete/) |

## Puesta en marcha

Hace falta Python 3.12 o posterior. Desde la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pallete.descargar      # descarga los originales públicos
python -m pallete.silver         # genera los datos limpios
python -m pytest                 # comprueba las reglas de limpieza
```

## Carpetas

| Carpeta | Contenido |
|---|---|
| `data/` | Instrucciones y reglas de revisión. Los datos no se versionan. |
| `docs/` | Proyecto, decisiones y entregas. |
| `notebooks/` | Exploración de la actividad 1. |
| `src/pallete/` | Código reutilizable: descarga y limpieza. |
| `tests/` | Pruebas. |
