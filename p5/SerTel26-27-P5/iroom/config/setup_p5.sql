-- Ejecutar como administrador de MySQL/MariaDB.
-- Conserva las tablas y los datos de las prácticas anteriores.
CREATE DATABASE IF NOT EXISTS iroom;
USE iroom;

CREATE TABLE IF NOT EXISTS sensors (
    time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    nombre VARCHAR(15),
    valor INTEGER
);

-- Credenciales del esqueleto de laboratorio.
CREATE USER IF NOT EXISTS 'adroom'@'localhost' IDENTIFIED BY 'adminroom';
GRANT SELECT, INSERT, UPDATE, DELETE ON iroom.sensors TO 'adroom'@'localhost';
