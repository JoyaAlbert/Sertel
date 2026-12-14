-- Distinguir cambios de color realizados dentro del mismo segundo.
-- Se conservan las columnas y los registros existentes.
USE iroom;
ALTER TABLE sensors MODIFY time TIMESTAMP(6) DEFAULT CURRENT_TIMESTAMP(6);
