-- Crea la base desde cero. Borra y reconstruye los tres esquemas, así que repetir
-- el proceso nunca duplica filas.
--   silver: copia de los CSV limpios, una tabla por fuente
--   modelo: entidades relacionadas mediante claves
--   gold:   tablas listas para la web, la estadística y los modelos

DROP SCHEMA IF EXISTS gold, modelo, silver CASCADE;
CREATE SCHEMA silver;
CREATE SCHEMA modelo;
CREATE SCHEMA gold;

-- ---------------------------------------------------------------- silver
CREATE TABLE silver.aesan_productos (
    ean text PRIMARY KEY, nombre text, marca text, denominacion_legal text,
    ingredientes text, categoria text NOT NULL, subcategoria text NOT NULL,
    energia_kj numeric, energia_kcal numeric, grasa_g numeric, saturadas_g numeric,
    hidratos_g numeric, azucares_g numeric, proteinas_g numeric, sal_g numeric,
    nutricion_completa boolean NOT NULL
);

CREATE TABLE silver.off_productos (
    ean text PRIMARY KEY, nombre text, marca text, cantidad text, categoria text,
    ingredientes text, alergenos text, trazas text, nutriscore text,
    energia_kj numeric, energia_kcal numeric, grasa_g numeric, saturadas_g numeric,
    hidratos_g numeric, azucares_g numeric, proteinas_g numeric, sal_g numeric,
    nutricion_completa boolean NOT NULL
);

-- Alimentos genéricos de CIQUAL (ANSES, Francia), por 100 g.
CREATE TABLE silver.ciqual_alimentos (
    codigo integer PRIMARY KEY, nombre text NOT NULL, grupo text,
    energia_kcal numeric, grasa_g numeric, saturadas_g numeric, hidratos_g numeric,
    azucares_g numeric, proteinas_g numeric, fibra_g numeric, alcohol_g numeric,
    energia_calculada boolean NOT NULL  -- la tabla no la daba y sale de sus componentes
);

CREATE TABLE silver.recetas (
    receta_id integer PRIMARY KEY, titulo text NOT NULL, categoria text NOT NULL,
    subcategoria text NOT NULL, ingredientes_texto text NOT NULL, pasos text NOT NULL,
    url text NOT NULL UNIQUE, minutos integer, comensales integer,
    ingredientes_separados boolean NOT NULL
);

CREATE TABLE silver.receta_lineas (
    receta_id integer NOT NULL, linea integer NOT NULL, texto text NOT NULL,
    PRIMARY KEY (receta_id, linea)
);

-- Reglas escritas por el equipo (data/reglas/).
CREATE TABLE silver.reglas_alimentos (
    alimento text PRIMARY KEY, grupo text NOT NULL, gramos_unidad numeric,
    gramos_envase numeric,  -- lata, bote o paquete típico; vacío si no hay un tamaño claro
    gramos_taza numeric,  -- taza o vaso; solo si no son los 200 g generales de `unidades.csv`
    alergenos text,
    nutricion_de text,  -- alimento cuya mediana se usa; vacío si ninguna es creíble
    codigo_ciqual integer,  -- alimento equivalente en CIQUAL, elegido a mano
    alias text
);

CREATE TABLE silver.reglas_categorias (
    subcategoria text NOT NULL,
    contiene text,  -- expresión regular sobre el nombre; vacía, la regla vale para todos
    grupo text,     -- vacío: con esas palabras no se puede saber
    UNIQUE NULLS NOT DISTINCT (subcategoria, contiene)
);

CREATE TABLE silver.reglas_unidades (
    unidad text PRIMARY KEY, gramos numeric, alias text NOT NULL
);

CREATE TABLE silver.reglas_alergenos (
    alergeno text PRIMARY KEY, alias text NOT NULL
);

-- ---------------------------------------------------------------- modelo
CREATE TABLE modelo.alimento (
    alimento_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre text NOT NULL UNIQUE,
    grupo text NOT NULL,
    gramos_unidad numeric CHECK (gramos_unidad > 0),
    gramos_envase numeric CHECK (gramos_envase > 0),
    gramos_taza numeric CHECK (gramos_taza > 0),
    alergenos text[] NOT NULL
);

CREATE TABLE modelo.alimento_alias (
    clave text PRIMARY KEY,
    alimento_id integer NOT NULL REFERENCES modelo.alimento
);

-- Nutrición por 100 g de un alimento genérico: la de CIQUAL o la mediana de sus productos.
CREATE TABLE modelo.alimento_nutricion (
    alimento_id integer PRIMARY KEY REFERENCES modelo.alimento,
    fuente text NOT NULL CHECK (fuente IN ('CIQUAL', 'AESAN', 'Open Food Facts')),
    productos integer CHECK (productos >= 3),  -- cuántos forman la mediana; vacío en CIQUAL
    energia_kcal numeric NOT NULL, grasa_g numeric NOT NULL, saturadas_g numeric NOT NULL,
    hidratos_g numeric NOT NULL, azucares_g numeric NOT NULL, proteinas_g numeric NOT NULL,
    CHECK ((fuente = 'CIQUAL') = (productos IS NULL))
);

CREATE TABLE modelo.unidad_alias (
    alias text PRIMARY KEY,
    unidad text NOT NULL,
    gramos numeric CHECK (gramos > 0)
);

CREATE TABLE modelo.producto (
    ean text PRIMARY KEY CHECK (ean ~ '^[0-9]{13}$'),
    nombre text NOT NULL,
    marca text,
    categoria text NOT NULL,
    subcategoria text NOT NULL,
    alimento_id integer REFERENCES modelo.alimento,
    grupo text,
    origen_grupo text CHECK (origen_grupo IN ('alimento', 'categoría')),
    nutriscore text CHECK (nutriscore IN ('a', 'b', 'c', 'd', 'e')),
    origen_nutricion text CHECK (origen_nutricion IN ('AESAN', 'Open Food Facts')),
    energia_kcal numeric CHECK (energia_kcal BETWEEN 0 AND 950),
    grasa_g numeric CHECK (grasa_g BETWEEN 0 AND 100),
    saturadas_g numeric CHECK (saturadas_g BETWEEN 0 AND 100),
    hidratos_g numeric CHECK (hidratos_g BETWEEN 0 AND 100),
    azucares_g numeric CHECK (azucares_g BETWEEN 0 AND 100),
    proteinas_g numeric CHECK (proteinas_g BETWEEN 0 AND 100),
    sal_g numeric CHECK (sal_g BETWEEN 0 AND 100),
    CHECK ((grupo IS NULL) = (origen_grupo IS NULL))
);

CREATE TABLE modelo.producto_alergeno (
    ean text NOT NULL REFERENCES modelo.producto,
    alergeno text NOT NULL,
    PRIMARY KEY (ean, alergeno)
);

CREATE TABLE modelo.receta (
    receta_id integer PRIMARY KEY,
    titulo text NOT NULL,
    categoria text NOT NULL,
    subcategoria text NOT NULL,
    pasos text NOT NULL,
    url text NOT NULL UNIQUE,
    minutos integer CHECK (minutos > 0),
    comensales integer CHECK (comensales > 0)
);

CREATE TABLE modelo.receta_ingrediente (
    receta_id integer NOT NULL REFERENCES modelo.receta,
    linea integer NOT NULL,
    texto text NOT NULL,
    cantidad numeric CHECK (cantidad > 0),
    unidad text,
    alimento_id integer REFERENCES modelo.alimento,
    gramos numeric CHECK (gramos > 0),
    PRIMARY KEY (receta_id, linea)
);
