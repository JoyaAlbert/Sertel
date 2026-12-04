/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19-11.8.6-MariaDB, for debian-linux-gnu (x86_64)
--
-- Host: localhost    Database: iroom
-- ------------------------------------------------------
-- Server version	11.8.6-MariaDB-5ubuntu0.1 from Ubuntu

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;

--
-- Table structure for table `capturaValor`
--

DROP TABLE IF EXISTS `capturaValor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `capturaValor` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `valor` decimal(10,3) NOT NULL,
  `sensorId` int(11) NOT NULL,
  `fecha` datetime NOT NULL,
  `parametroId` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_captura_sensor` (`sensorId`),
  KEY `fk_capturaValor_parametroId` (`parametroId`),
  CONSTRAINT `fk_capturaValor_parametroId` FOREIGN KEY (`parametroId`) REFERENCES `parametro` (`id`),
  CONSTRAINT `fk_captura_sensor` FOREIGN KEY (`sensorId`) REFERENCES `sensor` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `capturaValor`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `capturaValor` WRITE;
/*!40000 ALTER TABLE `capturaValor` DISABLE KEYS */;
INSERT INTO `capturaValor` VALUES
(1,22.000,1,'2026-12-03 10:00:00',1),
(2,32.000,1,'2026-12-03 10:01:00',1),
(3,8.000,1,'2026-12-03 10:02:00',1),
(4,23.500,1,'2026-12-03 11:00:00',1),
(5,31.500,1,'2026-12-03 11:01:00',1),
(6,9.500,1,'2026-12-03 11:02:00',1),
(7,24.000,1,'2026-12-03 12:00:00',1),
(8,35.000,1,'2026-12-03 12:01:00',1),
(9,6.000,1,'2026-12-03 12:02:00',1);
/*!40000 ALTER TABLE `capturaValor` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

-- Dump completed on 2026-12-03 21:57:31
