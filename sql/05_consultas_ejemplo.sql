-- Preguntas que hará la web, resueltas solo con gold. Resultados comentados en
-- docs/entregas/02_sql.md.

-- 1. ¿Qué puedo cocinar con mi cesta, en 30 minutos como mucho y sin huevo?
-- Se ordena por la parte de la receta que ya está en la cesta.
WITH cesta AS (
    -- Espirales de pasta, tomate triturado, cebolla, atún y ajo.
    SELECT DISTINCT alimento_id
    FROM gold.producto
    WHERE ean IN ('8430807003683', '8410244135215', '8436000140040',
                  '8410090510631', '8436046504509')
), necesarios AS (
    -- Una fila por ingrediente que se compra. Los no reconocidos cuentan como pendientes.
    SELECT DISTINCT receta_id, COALESCE(alimento, texto) AS ingrediente, alimento_id
    FROM gold.receta_ingrediente
    WHERE NOT es_basico
)
SELECT r.titulo, r.minutos, r.kcal_racion,
       count(c.alimento_id) AS tengo, count(*) AS necesito,
       string_agg(n.ingrediente, ', ' ORDER BY n.ingrediente)
           FILTER (WHERE c.alimento_id IS NULL) AS me_falta
FROM gold.receta AS r
JOIN necesarios AS n USING (receta_id)
LEFT JOIN cesta AS c USING (alimento_id)
WHERE r.apta_mvp AND r.minutos <= 30
  -- Con una alergia solo valen las recetas revisadas enteras.
  AND r.alergenos_revisados
  AND NOT ('huevo' = ANY (COALESCE(r.alergenos_detectados, '{}')))
GROUP BY r.receta_id
HAVING count(c.alimento_id) >= 2
ORDER BY count(c.alimento_id)::numeric / count(*) DESC, tengo DESC, r.receta_id
LIMIT 5;

-- 2. ¿Cuánto necesito de cada ingrediente si somos tres? Un hueco: el texto no permite calcularlo.
SELECT i.texto, i.alimento, round(i.gramos_por_persona * 3) AS gramos_para_tres
FROM gold.receta_ingrediente AS i
JOIN gold.receta AS r USING (receta_id)
WHERE r.titulo = 'Espaguetis a la mantequilla'
ORDER BY i.linea;

-- 3. ¿Hay otros tomates fritos con menos azúcar? Es una alternativa opcional, no una corrección.
SELECT nombre, azucares_g, sal_g,
       COALESCE(array_to_string(alergenos_declarados, ', '), 'no consta') AS alergenos
FROM gold.producto
WHERE alimento = 'tomate frito' AND azucares_g IS NOT NULL
ORDER BY azucares_g, ean
LIMIT 5;

-- 4. ¿Qué recetas usan más grupos de alimentos? Sirve para el objetivo de comer más variado.
SELECT titulo, grupos_distintos, minutos, kcal_racion, proteinas_racion_g
FROM gold.receta
WHERE apta_mvp AND kcal_racion IS NOT NULL
ORDER BY grupos_distintos DESC, minutos, receta_id
LIMIT 5;
