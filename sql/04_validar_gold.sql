-- Comprobaciones de gold. Cada una cuenta filas incorrectas, así que lo esperado es 0.
-- Si alguna falla, el cargador deshace todo y la base conserva la versión anterior.
CREATE TABLE gold.validacion AS
SELECT *, errores = 0 AS correcta
FROM (VALUES
    ('productos repetidos',
     (SELECT count(*) - count(DISTINCT ean) FROM gold.producto)),
    ('recetas repetidas',
     (SELECT count(*) - count(DISTINCT receta_id) FROM gold.receta)),
    ('líneas de receta repetidas',
     (SELECT count(*) - count(DISTINCT (receta_id, linea)) FROM gold.receta_ingrediente)),

    -- Las uniones no añaden ni pierden filas.
    ('productos: diferencia con AESAN',
     (SELECT abs((SELECT count(*) FROM gold.producto)
               - (SELECT count(*) FROM silver.aesan_productos)))),
    ('recetas: diferencia con silver',
     (SELECT abs((SELECT count(*) FROM gold.receta)
               - (SELECT count(*) FROM silver.recetas)))),
    ('líneas: diferencia con silver sin los títulos',
     (SELECT abs((SELECT count(*) FROM gold.receta_ingrediente)
               - (SELECT count(*) FROM silver.receta_lineas
                  WHERE btrim(modelo.simplificar(texto), '-*• ')
                        !~ '^(para|ingredientes|opcional)\y')))),

    -- Relaciones y valores obligatorios.
    ('líneas sin su receta',
     (SELECT count(*) FROM gold.receta_ingrediente
      WHERE receta_id NOT IN (SELECT receta_id FROM gold.receta))),
    ('alimento con identificador y sin nombre',
     (SELECT count(*) FROM gold.receta_ingrediente
      WHERE alimento_id IS NOT NULL AND alimento IS NULL)),
    ('productos sin nombre o categoría',
     (SELECT count(*) FROM gold.producto WHERE nombre IS NULL OR categoria IS NULL)),
    ('recetas aptas sin tiempo, comensales o ingredientes',
     (SELECT count(*) FROM gold.receta
      WHERE apta_mvp AND (minutos IS NULL OR comensales IS NULL OR ingredientes = 0))),

    ('grupo distinto del de su alimento',
     (SELECT count(*) FROM gold.producto AS p JOIN modelo.alimento AS a USING (alimento_id)
      WHERE p.grupo IS DISTINCT FROM a.grupo OR p.origen_grupo <> 'alimento')),
    ('reglas de categoría con un grupo que no existe',
     (SELECT count(*) FROM silver.reglas_categorias
      WHERE grupo NOT IN (SELECT grupo FROM modelo.alimento))),

    -- Sin CIQUAL cargada no se comprueba: es una fuente opcional.
    ('códigos de CIQUAL que no existen o no tienen todos los valores',
     (SELECT count(*) FROM silver.reglas_alimentos AS r
      LEFT JOIN silver.ciqual_alimentos AS c ON c.codigo = r.codigo_ciqual
      WHERE r.codigo_ciqual IS NOT NULL
        AND EXISTS (SELECT FROM silver.ciqual_alimentos)
        AND num_nulls(c.energia_kcal, c.grasa_g, c.saturadas_g, c.hidratos_g,
                      c.azucares_g, c.proteinas_g) > 0)),

    -- Rangos.
    ('productos con nutrientes imposibles',
     (SELECT count(*) FROM gold.producto
      WHERE energia_kcal NOT BETWEEN 0 AND 950
         OR greatest(grasa_g, saturadas_g, hidratos_g, azucares_g, proteinas_g, sal_g) > 100
         OR least(grasa_g, saturadas_g, hidratos_g, azucares_g, proteinas_g, sal_g) < 0)),
    ('recetas con cobertura fuera de 0 a 1',
     (SELECT count(*) FROM gold.receta WHERE cobertura_nutricion NOT BETWEEN 0 AND 1)),
    ('nutrición mostrada sin cumplir las condiciones',
     (SELECT count(*) FROM gold.receta
      WHERE kcal_racion IS NOT NULL AND (cobertura_nutricion < 0.8 OR kcal_racion > 2000))),
    ('raciones con más saturadas que grasa o más azúcares que hidratos',
     (SELECT count(*) FROM gold.receta
      WHERE saturadas_racion_g > grasa_racion_g + 0.1
         OR azucares_racion_g > hidratos_racion_g + 0.1)),
    ('alérgenos dados por revisados con líneas sin reconocer',
     (SELECT count(*) FROM gold.receta
      WHERE alergenos_revisados AND ingredientes <> ingredientes_reconocidos)),
    ('listas de alérgenos vacías en lugar de desconocidas',
     (SELECT count(*) FROM gold.producto WHERE cardinality(alergenos_declarados) = 0))
) AS t (comprobacion, errores);

-- Cuánto se ha podido relacionar. No es un error: indica qué falta por mejorar.
CREATE TABLE gold.cobertura AS
SELECT medida, filas, total, round(100.0 * filas / NULLIF(total, 0), 1) AS porcentaje
FROM (
    SELECT 1 AS orden, 'productos también en Open Food Facts' AS medida,
           count(o.ean) AS filas, count(*) AS total
    FROM gold.producto LEFT JOIN silver.off_productos AS o USING (ean)
    UNION ALL
    SELECT 2, 'productos con energía', count(energia_kcal), count(*) FROM gold.producto
    UNION ALL
    SELECT 3, 'productos con alérgenos declarados', count(alergenos_declarados), count(*)
    FROM gold.producto
    UNION ALL
    SELECT 4, 'productos asociados a un alimento', count(alimento_id), count(*)
    FROM gold.producto
    UNION ALL
    SELECT 5, 'productos con grupo de alimentos', count(grupo), count(*)
    FROM gold.producto
    UNION ALL
    SELECT 6, 'alimentos con nutrición', count(n.alimento_id), count(*)
    FROM modelo.alimento LEFT JOIN modelo.alimento_nutricion AS n USING (alimento_id)
    UNION ALL
    SELECT 7, 'líneas de receta con alimento', count(alimento_id), count(*)
    FROM gold.receta_ingrediente
    UNION ALL
    SELECT 8, 'líneas de receta con alimento y gramos',
           count(*) FILTER (WHERE alimento_id IS NOT NULL AND gramos IS NOT NULL), count(*)
    FROM gold.receta_ingrediente
    UNION ALL
    SELECT 9, 'recetas aptas para la primera versión',
           count(*) FILTER (WHERE apta_mvp), count(*) FROM gold.receta
    UNION ALL
    SELECT 10, 'recetas aptas con nutrición por ración',
           count(kcal_racion), count(*) FROM gold.receta WHERE apta_mvp
    UNION ALL
    SELECT 11, 'recetas aptas con todos los ingredientes reconocidos',
           count(*) FILTER (WHERE alergenos_revisados), count(*) FROM gold.receta WHERE apta_mvp
) AS t
ORDER BY orden;
