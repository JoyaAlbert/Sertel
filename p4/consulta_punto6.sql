USE iroom;

SELECT s.nombre AS sensor,
       ROUND(AVG(cv.valor), 2) AS media_celsius,
       MIN(cv.valor) AS minima_celsius,
       MAX(cv.valor) AS maxima_celsius
FROM capturaValor AS cv
INNER JOIN sensor AS s ON cv.sensorId = s.id
INNER JOIN parametro AS p ON cv.parametroId = p.id
WHERE p.nombre = 'Temperatura ambiente'
GROUP BY s.id, s.nombre
ORDER BY s.nombre, s.id;
