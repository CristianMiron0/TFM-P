-- Tablas finales: la web, la estadística y los modelos leen de aquí.

-- ------------------------------------------------------ gold.producto
-- Una fila por producto de la tienda (código de barras). Nutrientes por 100 g o 100 ml.
CREATE TABLE gold.producto AS
SELECT p.ean, p.nombre, p.marca, p.categoria, p.subcategoria,
       p.alimento_id, a.nombre AS alimento, p.grupo, p.origen_grupo,
       p.energia_kcal, p.grasa_g, p.saturadas_g, p.hidratos_g, p.azucares_g,
       p.proteinas_g, p.sal_g, p.origen_nutricion,
       p.nutriscore,
       -- NULL significa «no consta». Nunca significa «no lleva».
       t.alergenos AS alergenos_declarados
FROM modelo.producto AS p
LEFT JOIN modelo.alimento AS a USING (alimento_id)
LEFT JOIN (
    -- Se agrupa antes de unir: así un producto con tres alérgenos sigue siendo una fila.
    SELECT ean, array_agg(alergeno ORDER BY alergeno) AS alergenos
    FROM modelo.producto_alergeno
    GROUP BY ean
) AS t USING (ean);

ALTER TABLE gold.producto ADD PRIMARY KEY (ean);
CREATE INDEX ON gold.producto (alimento_id);
CREATE INDEX ON gold.producto (subcategoria);

-- ------------------------------------------------------ gold.receta_ingrediente
-- Una fila por línea de ingredientes, también las que no se han reconocido: la persona
-- debe poder leerlas siempre.
CREATE TABLE gold.receta_ingrediente AS
SELECT i.receta_id, i.linea, i.texto,
       i.alimento_id, a.nombre AS alimento, a.grupo,
       i.cantidad, i.unidad, i.gramos,
       round(i.gramos / r.comensales, 1) AS gramos_por_persona,
       -- Agua, sal o especias: apenas aportan nutrientes y no se piden en la cesta.
       COALESCE(a.grupo IN ('basico', 'especia', 'hierba'), false) AS es_basico
FROM modelo.receta_ingrediente AS i
JOIN modelo.receta AS r USING (receta_id)
LEFT JOIN modelo.alimento AS a USING (alimento_id);

ALTER TABLE gold.receta_ingrediente ADD PRIMARY KEY (receta_id, linea);
CREATE INDEX ON gold.receta_ingrediente (alimento_id);

-- ------------------------------------------------------ gold.receta
-- Una fila por receta. La nutrición es una estimación por ración con los ingredientes en
-- crudo, y solo se muestra si se pudo calcular al menos el 80 % de los ingredientes que
-- cuentan y lo que falta no pesa más del 20 %: sin esto, una carne con tomate cuya carne no
-- se reconoce tendría solo las calorías del tomate. Tampoco se muestra si pasa de 2.000 kcal
-- por ración: suele ser una masa o una salsa cuya ficha dice «1 comensal». Los tres límites
-- son provisionales hasta la actividad 3.
CREATE TABLE gold.receta AS
WITH lineas AS (
    SELECT i.receta_id,
           count(*) AS ingredientes,
           count(i.alimento_id) AS ingredientes_reconocidos,
           count(DISTINCT i.grupo) FILTER (WHERE NOT i.es_basico) AS grupos_distintos,
           round(count(*) FILTER (WHERE NOT i.es_basico AND i.gramos * n.energia_kcal IS NOT NULL)::numeric
                 / NULLIF(count(*) FILTER (WHERE NOT i.es_basico), 0), 2) AS cobertura_nutricion,
           COALESCE(sum(i.gramos) FILTER (WHERE NOT i.es_basico AND n.energia_kcal IS NULL)
                    / NULLIF(sum(i.gramos) FILTER (WHERE NOT i.es_basico), 0), 0) AS peso_sin_nutricion,
           sum(i.gramos * n.energia_kcal / 100) AS energia_kcal,
           sum(i.gramos * n.grasa_g / 100) AS grasa_g,
           sum(i.gramos * n.saturadas_g / 100) AS saturadas_g,
           sum(i.gramos * n.hidratos_g / 100) AS hidratos_g,
           sum(i.gramos * n.azucares_g / 100) AS azucares_g,
           sum(i.gramos * n.proteinas_g / 100) AS proteinas_g
    FROM gold.receta_ingrediente AS i
    LEFT JOIN modelo.alimento_nutricion AS n
           ON n.alimento_id = i.alimento_id AND NOT i.es_basico
    GROUP BY i.receta_id
), alergenos AS (
    SELECT i.receta_id, array_agg(DISTINCT t.valor ORDER BY t.valor) AS alergenos
    FROM gold.receta_ingrediente AS i
    JOIN modelo.alimento AS a USING (alimento_id)
    CROSS JOIN LATERAL unnest(a.alergenos) AS t(valor)
    GROUP BY i.receta_id
)
SELECT r.receta_id, r.titulo, r.categoria, r.subcategoria, r.minutos, r.comensales,
       COALESCE(l.ingredientes, 0) AS ingredientes,
       COALESCE(l.ingredientes_reconocidos, 0) AS ingredientes_reconocidos,
       COALESCE(l.grupos_distintos, 0) AS grupos_distintos,
       l.cobertura_nutricion,
       n.kcal_racion, n.grasa_racion_g, n.saturadas_racion_g, n.hidratos_racion_g,
       n.azucares_racion_g, n.proteinas_racion_g,
       a.alergenos AS alergenos_detectados,
       -- Si queda una línea sin reconocer, podría esconder un alérgeno.
       COALESCE(l.ingredientes = l.ingredientes_reconocidos, false) AS alergenos_revisados,
       -- Lo mínimo para proponerla: tiempo, comensales y lista de ingredientes.
       r.minutos IS NOT NULL AND r.comensales IS NOT NULL AND l.ingredientes IS NOT NULL
           AS apta_mvp,
       r.pasos, r.url
FROM modelo.receta AS r
LEFT JOIN lineas AS l USING (receta_id)
LEFT JOIN alergenos AS a USING (receta_id)
-- Si no se cumplen las tres condiciones, esta unión no encuentra fila y la nutrición queda vacía.
LEFT JOIN LATERAL (
    SELECT round(l.energia_kcal / r.comensales) AS kcal_racion,
           round(l.grasa_g / r.comensales, 1) AS grasa_racion_g,
           round(l.saturadas_g / r.comensales, 1) AS saturadas_racion_g,
           round(l.hidratos_g / r.comensales, 1) AS hidratos_racion_g,
           round(l.azucares_g / r.comensales, 1) AS azucares_racion_g,
           round(l.proteinas_g / r.comensales, 1) AS proteinas_racion_g
    WHERE l.cobertura_nutricion >= 0.8 AND l.peso_sin_nutricion <= 0.2
      AND l.energia_kcal <= 2000 * r.comensales
) AS n ON true;

ALTER TABLE gold.receta ADD PRIMARY KEY (receta_id);
ALTER TABLE gold.receta_ingrediente
    ADD FOREIGN KEY (receta_id) REFERENCES gold.receta;
