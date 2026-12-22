-- Relaciona las fuentes. El punto de unión es modelo.alimento: tanto un producto de la
-- tienda como una línea de receta apuntan al mismo alimento genérico.

-- ------------------------------------------------------ funciones de texto
-- Minúsculas, sin acentos ni paréntesis y con un solo espacio.
CREATE FUNCTION modelo.simplificar(texto text) RETURNS text
LANGUAGE sql IMMUTABLE AS $$
    SELECT btrim(regexp_replace(
        translate(regexp_replace(lower(texto), '\([^)]*\)', ' ', 'g'),
                  'áàäâéèëêíìïîóòöôúùüûñç', 'aaaaeeeeiiiioooouuuunc'),
        '\s+', ' ', 'g'), ' .,;:');
$$;

-- Clave de comparación: quita adjetivos de preparación y tamaño, y deja la raíz de cada
-- palabra para que «tomate» y «tomates» coincidan. No es una palabra real: solo compara.
-- «Carne picada», «queso fresco» y «levadura fresca» se respetan: son otros alimentos.
CREATE FUNCTION modelo.clave(texto text) RETURNS text
LANGUAGE sql IMMUTABLE AS $$
    SELECT btrim(regexp_replace(regexp_replace(regexp_replace(
        modelo.simplificar(texto),
        '\y(?<!carne |queso |levadura |harina )(al gusto|a gusto|opcional|picad[oa]s?|fresc[oa]s?|grandes?|median[oa]s?|pequen[oa]s?|pelad[oa]s?|cortad[oa]s?|trocead[oa]s?|laminad[oa]s?|machacad[oa]s?|majad[oa]s?|picadit[oa]s?|tajad[oa]s?|finamente|fin[oa]s?|madur[oa]s?|bland[oa]s?|tibi[oa]s?|templad[oa]s?|calientes?|chic[oa]s?|a temperatura ambiente|lavad[oa]s?|enter[oa]s?|natural(es)?|en (rodajas|juliana|cubos|dados|trozos|tiras|rama))\y',
        ' ', 'g'),
        '(\w{3,}?)(es|s|e)\y', '\1', 'g'),
        '\s+', ' ', 'g'));
$$;

-- «1½», «1/2», «1 1/2», «0,5» y «2-3» (se toma el primer número).
CREATE FUNCTION modelo.leer_cantidad(texto text) RETURNS numeric
LANGUAGE sql IMMUTABLE AS $$
    WITH partes AS (
        SELECT regexp_match(texto, '^(\d+)\s*/\s*([1-9]\d*)')           AS fraccion,
               regexp_match(texto, '^(\d+)\s+(\d+)\s*/\s*([1-9]\d*)')   AS mixta,
               substring(texto FROM '^\d+(?:[.,]\d+)?')                 AS entero,
               substring(texto FROM '^\d*\s*([½¼¾⅓⅔])')                 AS simbolo
    )
    SELECT NULLIF(CASE
        WHEN mixta IS NOT NULL THEN mixta[1]::numeric + mixta[2]::numeric / mixta[3]::numeric
        WHEN fraccion IS NOT NULL THEN fraccion[1]::numeric / fraccion[2]::numeric
        WHEN entero IS NOT NULL OR simbolo IS NOT NULL THEN
            COALESCE(replace(entero, ',', '.')::numeric, 0)
            + CASE simbolo WHEN '½' THEN 0.5 WHEN '¼' THEN 0.25 WHEN '¾' THEN 0.75
                           WHEN '⅓' THEN 0.333 WHEN '⅔' THEN 0.667 ELSE 0 END
    END, 0)
    FROM partes;
$$;

-- ------------------------------------------------------ alimentos y alias
INSERT INTO modelo.alimento (nombre, grupo, gramos_unidad, gramos_envase, gramos_taza, alergenos)
SELECT alimento, grupo, gramos_unidad, gramos_envase, gramos_taza,
       COALESCE(string_to_array(alergenos, ','), '{}')
FROM silver.reglas_alimentos
ORDER BY alimento COLLATE "C";  -- mismo identificador en cualquier ordenador

-- El nombre también es un alias. Si dos alimentos comparten clave, la clave primaria
-- detiene la carga: es un error de las reglas que hay que corregir a mano.
INSERT INTO modelo.alimento_alias (clave, alimento_id)
SELECT DISTINCT modelo.clave(t.valor), a.alimento_id
FROM silver.reglas_alimentos AS r
JOIN modelo.alimento AS a ON a.nombre = r.alimento
CROSS JOIN LATERAL regexp_split_to_table(concat_ws('|', r.alimento, r.alias), '\|') AS t(valor)
WHERE t.valor <> '';

INSERT INTO modelo.unidad_alias (alias, unidad, gramos)
SELECT t.valor, r.unidad, r.gramos
FROM silver.reglas_unidades AS r
CROSS JOIN LATERAL regexp_split_to_table(r.alias, '\|') AS t(valor);

-- Con las estadísticas al día, PostgreSQL elige mejor cómo hacer las uniones.
ANALYZE silver.aesan_productos, silver.off_productos, silver.receta_lineas, modelo.alimento_alias;

-- ------------------------------------------------------ productos
-- AESAN manda. Open Food Facts se une por código de barras, uno a uno, y aporta la
-- nutrición completa solo cuando AESAN no da ningún valor: no se mezclan dos etiquetas.
--
-- El alimento se busca primero en la denominación legal. El nombre comercial es menos
-- fiable: «CAMPOFRIO LECHE» son salchichas y «AHIMSA SALCHICHA» es vegetal. Por eso no se
-- usa en las categorías donde engaña ni cuando contradice a una sección clara de la tienda.
--
-- El grupo es el del alimento. Si no se sabe qué alimento es, sale de la sección de la
-- tienda («Quesos madurados» es lácteo). Un grupo así no dice qué alimento es, y por eso
-- no sirve para unir el producto con una receta.
INSERT INTO modelo.producto
WITH categoria AS MATERIALIZED (
    -- Una regla con palabras gana a la general, y entre dos con palabras gana la que deja
    -- el grupo vacío: ante la duda, no se asigna.
    SELECT DISTINCT ON (a.ean) a.ean, c.grupo
    FROM silver.aesan_productos AS a
    JOIN silver.reglas_categorias AS c USING (subcategoria)
    WHERE c.contiene IS NULL
       OR modelo.simplificar(concat_ws(' ', a.nombre, a.denominacion_legal)) ~ c.contiene
    ORDER BY a.ean, c.contiene IS NULL, c.grupo NULLS FIRST, c.contiene
)
SELECT a.ean,
       COALESCE(a.nombre, a.denominacion_legal, o.nombre, 'Producto sin nombre'),
       a.marca, a.categoria, a.subcategoria,
       alimento.alimento_id,
       COALESCE(alimento.grupo, c.grupo),
       CASE WHEN alimento.grupo IS NOT NULL THEN 'alimento'
            WHEN c.grupo IS NOT NULL THEN 'categoría' END,
       CASE WHEN o.nutriscore IN ('a', 'b', 'c', 'd', 'e') THEN o.nutriscore END,
       n.origen, n.energia_kcal, n.grasa_g, n.saturadas_g, n.hidratos_g,
       n.azucares_g, n.proteinas_g, n.sal_g
FROM silver.aesan_productos AS a
LEFT JOIN silver.off_productos AS o USING (ean)
LEFT JOIN modelo.alimento_alias AS por_denominacion
       ON por_denominacion.clave = modelo.clave(a.denominacion_legal)
LEFT JOIN categoria AS c USING (ean)
LEFT JOIN (
    SELECT l.clave, l.alimento_id, f.grupo
    FROM modelo.alimento_alias AS l JOIN modelo.alimento AS f USING (alimento_id)
) AS por_nombre
       ON por_nombre.clave = modelo.clave(replace(a.nombre, a.marca, ''))
      AND a.subcategoria NOT IN ('Alternativa vegetal', 'Platos preparados',
                                 'Crema de cacao y cremas de frutos secos')
      AND NOT (c.grupo IN ('carne', 'lacteo', 'dulce') AND por_nombre.grupo <> c.grupo)
LEFT JOIN modelo.alimento AS encontrado
       ON encontrado.alimento_id = COALESCE(por_denominacion.alimento_id, por_nombre.alimento_id)
-- Un bote de «garbanzos» está cocido aunque la etiqueta no lo diga: lo dice su sección.
LEFT JOIN modelo.alimento
       ON alimento.nombre = CASE WHEN a.subcategoria = 'Legumbres cocidas'
                                 THEN regexp_replace(encontrado.nombre, ' sec([oa])$', ' cocid\1')
                                 ELSE encontrado.nombre END
LEFT JOIN LATERAL (
    SELECT 'AESAN' AS origen, a.energia_kcal, a.grasa_g, a.saturadas_g, a.hidratos_g,
           a.azucares_g, a.proteinas_g, a.sal_g
    WHERE num_nonnulls(a.energia_kcal, a.grasa_g, a.saturadas_g, a.hidratos_g,
                       a.azucares_g, a.proteinas_g, a.sal_g) > 0
    UNION ALL
    SELECT 'Open Food Facts', o.energia_kcal, o.grasa_g, o.saturadas_g, o.hidratos_g,
           o.azucares_g, o.proteinas_g, o.sal_g
    WHERE o.nutricion_completa
      AND num_nonnulls(a.energia_kcal, a.grasa_g, a.saturadas_g, a.hidratos_g,
                       a.azucares_g, a.proteinas_g, a.sal_g) = 0
) AS n ON true;

-- Open Food Facts escribe los alérgenos en inglés y a veces en otros idiomas. Aquí pasan
-- a los 14 de declaración obligatoria en la Unión Europea, con los mismos nombres que
-- usan los alimentos. Los textos que no son ninguno de los 14 (kiwi, «none») se omiten.
INSERT INTO modelo.producto_alergeno (ean, alergeno)
SELECT DISTINCT p.ean, r.alergeno
FROM modelo.producto AS p
JOIN silver.off_productos AS o USING (ean)
CROSS JOIN LATERAL regexp_split_to_table(o.alergenos, ',') AS t(valor)
JOIN silver.reglas_alergenos AS r
  ON lower(btrim(t.valor)) = ANY (string_to_array(r.alias, '|'));

-- ------------------------------------------------------ nutrición de los alimentos
-- Un alimento fresco o básico toma los valores de CIQUAL si el equipo le ha asignado un
-- código en data/reglas/alimentos.csv. Los demás, sobre todo elaborados que cambian de un
-- país a otro (chorizo, tomate frito), usan la mediana de los productos vendidos en España.
--
-- La mediana (el valor central) resiste mejor que la media un producto mal etiquetado.
-- Se prefiere AESAN con cinco productos o más; después, Open Food Facts, que se busca por
-- nombre; y, si no hay otra cosa, AESAN con tres o cuatro. Con menos, queda sin dato.
-- La regla «nutricion_de» se deja vacía si la mediana se revisó y no es creíble: por ejemplo,
-- «sandía» da 97 kcal porque en las tiendas ese nombre lo llevan sobre todo golosinas.
-- También permite tomarla de otro alimento muy parecido (pimiento verde, de pimiento).
INSERT INTO modelo.alimento_nutricion
WITH candidatos AS (
    SELECT alimento_id, 'AESAN' AS fuente, energia_kcal, grasa_g, saturadas_g,
           hidratos_g, azucares_g, proteinas_g
    FROM modelo.producto
    WHERE alimento_id IS NOT NULL
    UNION ALL
    SELECT l.alimento_id, 'Open Food Facts', o.energia_kcal, o.grasa_g, o.saturadas_g,
           o.hidratos_g, o.azucares_g, o.proteinas_g
    FROM silver.off_productos AS o
    JOIN modelo.alimento_alias AS l ON l.clave = modelo.clave(o.nombre)
    WHERE o.nutricion_completa AND length(o.nombre) < 40
), medianas AS MATERIALIZED (  -- se calculan una vez, no una por alimento
    SELECT alimento_id, fuente, count(*) AS productos,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY energia_kcal)::numeric AS energia_kcal,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY grasa_g)::numeric AS grasa_g,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY saturadas_g)::numeric AS saturadas_g,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY hidratos_g)::numeric AS hidratos_g,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY azucares_g)::numeric AS azucares_g,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY proteinas_g)::numeric AS proteinas_g
    FROM candidatos
    WHERE num_nulls(energia_kcal, grasa_g, saturadas_g, hidratos_g, azucares_g, proteinas_g) = 0
    GROUP BY alimento_id, fuente
)
SELECT DISTINCT ON (a.alimento_id)
       a.alimento_id, m.fuente, m.productos, m.energia_kcal, m.grasa_g, m.saturadas_g,
       m.hidratos_g, m.azucares_g, m.proteinas_g
FROM modelo.alimento AS a
JOIN silver.reglas_alimentos AS r ON r.alimento = a.nombre
LEFT JOIN silver.reglas_alimentos AS otro ON otro.alimento = r.nutricion_de
LEFT JOIN modelo.alimento AS origen ON origen.nombre = r.nutricion_de
CROSS JOIN LATERAL (
    SELECT 1 AS orden, 'CIQUAL' AS fuente, NULL::bigint AS productos, c.energia_kcal,
           c.grasa_g, c.saturadas_g, c.hidratos_g, c.azucares_g, c.proteinas_g
    FROM silver.ciqual_alimentos AS c
    WHERE c.codigo = COALESCE(r.codigo_ciqual, otro.codigo_ciqual)
    UNION ALL
    SELECT CASE WHEN productos >= 5 THEN 2 ELSE 3 END, fuente, productos, energia_kcal,
           grasa_g, saturadas_g, hidratos_g, azucares_g, proteinas_g
    FROM medianas
    WHERE medianas.alimento_id = origen.alimento_id
      AND (productos >= 5 OR (fuente = 'AESAN' AND productos >= 3))
) AS m
ORDER BY a.alimento_id, m.orden, m.fuente;

-- ------------------------------------------------------ recetas
INSERT INTO modelo.receta
SELECT receta_id, titulo, categoria, subcategoria, pasos, url, minutos, comensales
FROM silver.recetas;

-- Cada línea se lee en tres pasos: cantidad, unidad y alimento. MATERIALIZED guarda el
-- resultado de cada paso; sin él, PostgreSQL repite la limpieza de texto por cada unidad.
-- Más de 1,5 kg de un alimento por persona es una errata del original («500 litros de
-- caldo»): se conserva el texto y no se calculan los gramos.
INSERT INTO modelo.receta_ingrediente
WITH limpia AS MATERIALIZED (
    -- «Media cebolla» y «una pizca» también son cantidades. «gr.» pasa a «gr».
    SELECT receta_id, linea, texto,
           regexp_replace(regexp_replace(
               btrim(regexp_replace(modelo.simplificar(texto), '([a-z])\. ?', '\1 ', 'g'), '-*• '),
               '^(media|medio) ', '½ '), '^(un|una|unas|unos) ', '1 ') AS simple
    FROM silver.receta_lineas
), con_cantidad AS MATERIALIZED (
    SELECT receta_id, linea, texto, modelo.leer_cantidad(simple) AS cantidad,
           btrim(regexp_replace(simple,
                 '^[\d½¼¾⅓⅔]+([.,/\s-]*[\d½¼¾⅓⅔]+)*\s*', '')) AS resto
    FROM limpia
    -- «Para la masa» o «Para 4 personas» son títulos, no ingredientes.
    WHERE simple !~ '^(para|ingredientes|opcional)\y'
), con_unidad AS MATERIALIZED (
    SELECT c.*, u.unidad, u.gramos AS gramos_por_unidad,
           regexp_replace(
               CASE WHEN u.alias IS NULL THEN c.resto
                    ELSE btrim(substr(c.resto, length(u.alias) + 1)) END,
               '^((pequen[oa]s?|grandes?|buen[oa]?) )?(de |del )?| y$', '', 'g') AS nombre
    FROM con_cantidad AS c
    LEFT JOIN LATERAL (
        -- La unidad más larga gana: «cucharada de postre» antes que «cucharada».
        SELECT * FROM modelo.unidad_alias
        WHERE starts_with(c.resto, alias || ' ')
        ORDER BY length(alias) DESC
        LIMIT 1
    ) AS u ON c.cantidad IS NOT NULL
)
SELECT c.receta_id, c.linea, c.texto, c.cantidad, c.unidad, a.alimento_id,
       CASE WHEN peso.gramos <= 1500 * COALESCE(r.comensales, 4) THEN peso.gramos END
FROM con_unidad AS c
JOIN modelo.receta AS r USING (receta_id)
LEFT JOIN modelo.alimento_alias AS exacto ON exacto.clave = modelo.clave(c.nombre)
-- «mantequilla o margarina»: si no se reconoce entero, se usa la primera opción.
LEFT JOIN modelo.alimento_alias AS primera
       ON primera.clave = modelo.clave(split_part(c.nombre, ' o ', 1))
LEFT JOIN modelo.alimento AS a
       ON a.alimento_id = COALESCE(exacto.alimento_id, primera.alimento_id)
CROSS JOIN LATERAL (
    SELECT replace(partes[1], ',', '.')::numeric
           * CASE WHEN partes[2] LIKE 'k%' THEN 1000 ELSE 1 END AS gramos
    FROM (SELECT regexp_match(lower(c.texto),
                              '\(\s*(?:de |unos )?(\d+(?:[.,]\d+)?) ?(kg|gramos|grs|gr|g|ml)\y')) AS t (partes)
) AS escrito
CROSS JOIN LATERAL (
    SELECT CASE
        -- «1 lata de tomate (400 g)»: lo que dice el texto vale más que cualquier estimación.
        -- Con «cada uno» o «cada lata» es el peso de una pieza; si no, el de toda la línea.
        WHEN escrito.gramos IS NOT NULL
             AND COALESCE(c.unidad, '') NOT IN ('gramo', 'kilogramo', 'mililitro', 'centilitro', 'litro')
            THEN escrito.gramos * CASE WHEN c.texto ~* '\ycada\y' THEN c.cantidad ELSE 1 END
        -- Una taza o un vaso de harina pesan menos que los de agua.
        WHEN c.unidad IN ('taza', 'vaso') AND a.gramos_taza IS NOT NULL THEN c.cantidad * a.gramos_taza
        WHEN c.gramos_por_unidad IS NOT NULL THEN c.cantidad * c.gramos_por_unidad
        -- «2 cebollas» o «2 unidades de cebolla»: peso medio estimado del alimento.
        WHEN c.unidad IS NULL OR c.unidad = 'unidad' THEN c.cantidad * a.gramos_unidad
        -- Con más de cuatro envases suelen ser individuales («15 paquetes de galletas»).
        WHEN c.unidad = 'envase' AND c.cantidad <= 4 THEN c.cantidad * a.gramos_envase
    END AS gramos
) AS peso;

CREATE INDEX ON modelo.receta_ingrediente (alimento_id);
CREATE INDEX ON modelo.producto (alimento_id);
