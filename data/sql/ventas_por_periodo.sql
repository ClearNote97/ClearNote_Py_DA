-- EJEMPLO (bórralo al empezar tu proyecto): ventas de un periodo en ciertas ciudades.
-- Parámetros:  :desde (fecha, incluida)   :hasta (fecha, excluida)   :ciudades (lista)
SELECT id_venta, fecha, ciudad, monto
FROM ventas
WHERE fecha >= :desde
  AND fecha < :hasta
  AND ciudad IN :ciudades
ORDER BY fecha, id_venta
