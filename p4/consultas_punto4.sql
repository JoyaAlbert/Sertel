USE iroom;

SELECT cv.valor, cv.fecha, p.umbralUp1, p.umbralDown1,
       s.nombre AS nombre_sensor
FROM capturaValor AS cv
INNER JOIN parametro AS p ON cv.parametroId = p.id
INNER JOIN sensor AS s ON cv.sensorId = s.id
ORDER BY cv.fecha, cv.id;

SELECT cv.valor, cv.fecha, p.umbralUp1, p.umbralDown1,
       s.nombre AS nombre_sensor
FROM capturaValor AS cv
INNER JOIN parametro AS p ON cv.parametroId = p.id
INNER JOIN sensor AS s ON cv.sensorId = s.id
WHERE cv.valor > p.umbralUp1 OR cv.valor < p.umbralDown1
ORDER BY cv.fecha, cv.id;
