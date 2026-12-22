# Pallete

Aplicación web que acompaña la compra online: explica qué aporta la cesta y propone recetas según el tiempo, los comensales, las alergias y el objetivo de cada persona. TFM del Máster en Data Science e IA de Evolve.

**Estado:** actividades 0 y 1 entregadas; actividad 2 (SQL) construida, pendiente de la revisión del equipo.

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
- [Modelo de datos y diccionario](docs/modelo_datos.md)
- [Aplicación web: pantallas y API](docs/web.md)
- [Datos: fuentes, condiciones de uso y cómo generarlos](data/README.md)

| Actividad | Entrega | Código |
|---|---|---|
| 0. Ideas | [00_ideas.md](docs/entregas/00_ideas.md) | |
| 1. Python | [01_python.md](docs/entregas/01_python.md) | [AESAN](notebooks/Alimentos_cesta-1.ipynb) · [recetas](notebooks/recetas_cesta.ipynb) · [Open Food Facts](notebooks/openFoodFacts.ipynb) · [BEDCA](notebooks/alimentos_bedca.ipynb) · [limpieza para SQL](src/pallete/) |
| 2. SQL | [02_sql.md](docs/entregas/02_sql.md) | [scripts SQL](sql/) · [carga](src/pallete/base_datos.py) |

## Puesta en marcha

Hace falta Python 3.12 o posterior. Desde la raíz del repositorio:

```bash
python -m venv .venv             # en Windows: py -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pallete.descargar      # descarga los originales públicos
python -m pallete.silver         # genera los datos limpios
python -m pytest                 # comprueba las reglas de limpieza
```

### Aplicación web

```bash
python -m uvicorn pallete.web.app:app --reload
```

Se abre en <http://localhost:8000>. Sin base de datos muestra 15 productos y 6 recetas inventados, y lo avisa. Con `DATABASE_URL` en `.env` usa las tablas gold. Cómo está hecha: [docs/web.md](docs/web.md).

### Base de datos

Con [Docker](https://docs.docker.com/get-started/get-docker/) instalado y arrancado:

```bash
cp .env.example .env             # en Windows: copy. Después cambia la contraseña en todas sus líneas
docker compose up -d             # arranca PostgreSQL
python -m pallete.base_datos     # carga los datos y construye gold
docker compose exec base psql -U pallete    # abre la consola SQL
```

Si Docker avisa de que el puerto 5432 no está disponible (`ports are not available`), elige otro con `POSTGRES_PORT` en `.env` y pon el mismo en `DATABASE_URL`.

Si ya tienes PostgreSQL instalado, crea una base vacía y pon su dirección en `DATABASE_URL`, dentro de `.env`. La carga **borra y reconstruye** los esquemas `silver`, `modelo` y `gold` de esa base.

Las pruebas del SQL necesitan otra base, porque también la borran. Créala y activa `DATABASE_URL_PRUEBAS` en `.env`. Sin ella, pytest las omite.

```bash
docker compose exec base createdb -U pallete pallete_pruebas
python -m pytest
```

## Carpetas

| Carpeta | Contenido |
|---|---|
| `data/` | Instrucciones y reglas de revisión. Los datos no se versionan. |
| `docs/` | Proyecto, decisiones y entregas. |
| `notebooks/` | Exploración de la actividad 1. |
| `sql/` | Creación de tablas, gold, comprobaciones y consultas de ejemplo. |
| `src/pallete/` | Código reutilizable: descarga, limpieza y carga. |
| `src/pallete/web/` | Aplicación web: servidor, pantallas y datos de ejemplo. |
| `tests/` | Pruebas. |
