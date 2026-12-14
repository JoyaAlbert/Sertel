-- Ejecutar como administrador de MySQL/MariaDB.
USE iroom;

CREATE TABLE IF NOT EXISTS urls (
    codigo VARCHAR(30) PRIMARY KEY,
    url VARCHAR(2048) NOT NULL
);

GRANT SELECT, INSERT ON iroom.urls TO 'adroom'@'localhost';

-- Ejemplos para probar el acortador. No se sobrescriben códigos existentes.
INSERT IGNORE INTO urls(codigo, url) VALUES
('Python', 'https://www.python.org/'),
('Flask', 'https://flask.palletsprojects.com/');
