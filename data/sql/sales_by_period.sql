-- EXAMPLE (delete it when you start your project): sales for a period in certain cities.
-- Parameters:  :start (date, included)   :end (date, excluded)   :cities (list)
SELECT sale_id, sale_date AS "date", city, amount
FROM sales
WHERE sale_date >= :start
  AND sale_date < :end
  AND city IN :cities
ORDER BY sale_date, sale_id
