USE iroom;

START TRANSACTION;

INSERT INTO capturaValor (valor, sensorId, fecha, parametroId) VALUES
(24, 1, '2026-12-03 12:00:00', 1),
(35, 1, '2026-12-03 12:01:00', 1),
(6,  1, '2026-12-03 12:02:00', 1);

COMMIT;

SELECT COUNT(*) AS capturas_totales FROM capturaValor;
