-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 11-12-2026 a las 05:46:12
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `bd_transporte`
--
CREATE DATABASE IF NOT EXISTS `bd_transporte` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE `bd_transporte`;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `asignacion`
--

DROP TABLE IF EXISTS `asignacion`;
CREATE TABLE `asignacion` (
  `id` int(11) NOT NULL,
  `unidad_id` int(11) NOT NULL,
  `ruta_id` int(11) NOT NULL,
  `fecha_inicio` date NOT NULL,
  `fecha_fin` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `asignacion`
--

INSERT INTO `asignacion` (`id`, `unidad_id`, `ruta_id`, `fecha_inicio`, `fecha_fin`) VALUES
(1, 1, 1, '2026-11-01', NULL),
(2, 2, 1, '2026-11-01', NULL),
(3, 3, 2, '2026-11-10', NULL),
(4, 4, 3, '2026-01-01', '2026-06-30'),
(5, 6, 4, '2026-12-10', NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `horario`
--

DROP TABLE IF EXISTS `horario`;
CREATE TABLE `horario` (
  `id` int(11) NOT NULL,
  `recorrido_id` int(11) NOT NULL,
  `tipo_dia` enum('dia_habil','sabado','domingo_feriado') NOT NULL,
  `hora_inicio` time NOT NULL,
  `hora_fin` time NOT NULL,
  `intervalo_min` int(11) DEFAULT NULL,
  `es_referencial` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `horario`
--

INSERT INTO `horario` (`id`, `recorrido_id`, `tipo_dia`, `hora_inicio`, `hora_fin`, `intervalo_min`, `es_referencial`) VALUES
(1, 1, 'dia_habil', '05:30:00', '21:00:00', 8, 1),
(2, 2, 'dia_habil', '06:00:00', '21:30:00', 8, 1),
(3, 3, 'dia_habil', '06:00:00', '20:00:00', 10, 1),
(4, 4, 'sabado', '07:00:00', '21:00:00', NULL, 0),
(5, 3, 'dia_habil', '06:14:00', '20:15:00', NULL, 1);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `macrodistrito`
--

DROP TABLE IF EXISTS `macrodistrito`;
CREATE TABLE `macrodistrito` (
  `id` int(11) NOT NULL,
  `nombre` varchar(80) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `macrodistrito`
--

INSERT INTO `macrodistrito` (`id`, `nombre`) VALUES
(1, 'Macrodistrito Centro'),
(2, 'Macrodistrito Sur');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `parada`
--

DROP TABLE IF EXISTS `parada`;
CREATE TABLE `parada` (
  `id` int(11) NOT NULL,
  `zona_id` int(11) NOT NULL,
  `nombre` varchar(120) NOT NULL,
  `referencia` varchar(200) NOT NULL,
  `estado` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `parada`
--

INSERT INTO `parada` (`id`, `zona_id`, `nombre`, `referencia`, `estado`) VALUES
(1, 1, 'Plaza Isabel La Católica', 'Rotonda principal Av. Arce', 'Activa'),
(2, 2, 'Plaza Villarroel', 'Frente a la estación Mi Teleférico Línea Blanca', 'Activa'),
(3, 2, 'Plaza Triangula', 'Esquina Av. Saavedra y Calle Lucas Jaimes', 'Activa'),
(4, 3, 'Calle 17 de Obrajes', 'Pasarela peatonal Av. Hernando Siles', 'Activa'),
(5, 4, 'Calle 21 de Calacoto', 'Frente a Iglesia San Miguel', 'Activa'),
(6, 3, 'Calle 12 de Obrajes', 'Plaza de la Loba', 'Activa'),
(7, 5, 'Estacion verde del Teleferico', 'Calle 13 de Calacoto', 'Activa');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `recorrido`
--

DROP TABLE IF EXISTS `recorrido`;
CREATE TABLE `recorrido` (
  `id` int(11) NOT NULL,
  `ruta_id` int(11) NOT NULL,
  `sentido` enum('ida','vuelta') NOT NULL,
  `descripcion` varchar(150) DEFAULT NULL,
  `estado` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `recorrido`
--

INSERT INTO `recorrido` (`id`, `ruta_id`, `sentido`, `descripcion`, `estado`) VALUES
(1, 1, 'ida', 'Villa Fátima -> Miraflores -> San Jorge -> Obrajes -> Calacoto', 'Activo'),
(2, 1, 'vuelta', 'Calacoto -> Obrajes -> San Jorge -> Miraflores -> Villa Fátima', 'Activo'),
(3, 2, 'ida', 'Sopocachi -> San Jorge -> Obrajes -> Calacoto', 'Activo'),
(4, 3, 'ida', 'Cementerio -> Sopocachi -> Miraflores -> Villa Fátima', 'Activo'),
(5, 4, 'ida', NULL, ''),
(6, 4, 'vuelta', NULL, '');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `recorrido_parada`
--

DROP TABLE IF EXISTS `recorrido_parada`;
CREATE TABLE `recorrido_parada` (
  `recorrido_id` int(11) NOT NULL,
  `parada_id` int(11) NOT NULL,
  `orden` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `recorrido_parada`
--

INSERT INTO `recorrido_parada` (`recorrido_id`, `parada_id`, `orden`) VALUES
(1, 1, 1),
(1, 2, 2),
(1, 3, 3),
(1, 4, 4),
(1, 5, 5),
(2, 1, 5),
(2, 2, 4),
(2, 3, 3),
(2, 4, 2),
(2, 5, 1),
(3, 3, 2),
(3, 5, 3);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `rol`
--

DROP TABLE IF EXISTS `rol`;
CREATE TABLE `rol` (
  `id` int(11) NOT NULL,
  `nombre` varchar(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `rol`
--

INSERT INTO `rol` (`id`, `nombre`) VALUES
(1, 'administrador'),
(2, 'operador');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ruta`
--

DROP TABLE IF EXISTS `ruta`;
CREATE TABLE `ruta` (
  `id` int(11) NOT NULL,
  `tipo_transporte_id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(255) DEFAULT NULL,
  `estado` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `ruta`
--

INSERT INTO `ruta` (`id`, `tipo_transporte_id`, `nombre`, `descripcion`, `estado`) VALUES
(1, 1, 'Línea 212', 'Ruta troncal Villa Fátima - Calacoto vía Miraflores y Obrajes', 'Activa'),
(2, 2, 'Trufi 404', 'Servicio directo Sopocachi - Zona Sur', 'Activa'),
(3, 3, 'Micro M-15', 'Ruta Cementerio General - Miraflores - Villa Fátima', 'Activa'),
(4, 5, 'Teleferico Verde', 'Ruta Irpavi - Obrajes -  Curva de Olguin', 'Activa'),
(5, 5, 'Teleferico Amarillo', NULL, 'Activa');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `tipo_transporte`
--

DROP TABLE IF EXISTS `tipo_transporte`;
CREATE TABLE `tipo_transporte` (
  `id` int(11) NOT NULL,
  `nombre` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `tipo_transporte`
--

INSERT INTO `tipo_transporte` (`id`, `nombre`) VALUES
(5, 'mi teleférico'),
(3, 'micro'),
(1, 'minibús'),
(4, 'puma katari'),
(2, 'trufi');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `unidad`
--

DROP TABLE IF EXISTS `unidad`;
CREATE TABLE `unidad` (
  `id` int(11) NOT NULL,
  `placa` varchar(15) NOT NULL,
  `marca` varchar(50) DEFAULT NULL,
  `modelo` varchar(50) DEFAULT NULL,
  `capacidad` int(11) NOT NULL,
  `estado` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `unidad`
--

INSERT INTO `unidad` (`id`, `placa`, `marca`, `modelo`, `capacidad`, `estado`) VALUES
(1, '4521-KLP', 'Toyota', 'Hiace 2019', 14, 'Mantenimiento'),
(2, '3890-TBN', 'Nissan', 'Urvan 2020', 15, 'Operativa'),
(3, '5104-RFD', 'Toyota', 'Corolla 2018', 4, 'Operativa'),
(4, '2987-LPM', 'Mercedes-Benz', 'LO-915', 32, 'Operativa'),
(5, '4112-XYZ', 'King Long', 'XMQ6531', 14, 'Mantenimiento'),
(6, '-', NULL, NULL, 6, 'Operativa');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuario`
--

DROP TABLE IF EXISTS `usuario`;
CREATE TABLE `usuario` (
  `id` int(11) NOT NULL,
  `rol_id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `correo` varchar(120) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `estado` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuario`
--

INSERT INTO `usuario` (`id`, `rol_id`, `nombre`, `correo`, `password_hash`, `estado`) VALUES
(1, 1, 'Administrador de prueba', 'admin@ejemplo.com', 'scrypt:32768:8:1$hzumL06BGRPIez52$8015039edb1d6c2213fd3840945a072222c3f9b25fae3f9f591fb14e60a1c6fd883697e3f1152f947bd6f18c49c32d0ac5633c110860b3407867d822503743b4', 'Activa'),
(2, 2, 'Operador de prueba', 'operador@ejemplo.com', 'scrypt:32768:8:1$82UqEY6XT74l8g19$6672fd3240264a1ff03b276cde55501d96a2ee0e0d5b070c663632cdccf1d2dca4fcc082307f88dafc44d8f1e72bceb46b4307872c9288c103109f6ce7aebe42', 'Activa'),
(3, 2, 'Carlos Mamani Quispe', 'carlos@ejemplo.com', 'scrypt:32768:8:1$LzEmVa1uG3ZzmfNz$c63810962a53070c70d48860200db3e4b38d4a132eed55abfa4b8bb43d16da6c523a0ea5b38b1cb99408478cdf0c0e5adb0c041b059c42bb3c2e4d2d43cb41c7', 'Activa');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `zona`
--

DROP TABLE IF EXISTS `zona`;
CREATE TABLE `zona` (
  `id` int(11) NOT NULL,
  `macrodistrito_id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `zona`
--

INSERT INTO `zona` (`id`, `macrodistrito_id`, `nombre`) VALUES
(1, 1, 'San Jorge'),
(2, 1, 'Miraflores'),
(3, 2, 'Obrajes'),
(4, 2, 'Calacoto'),
(5, 2, 'Irpavi');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `asignacion`
--
ALTER TABLE `asignacion`
  ADD PRIMARY KEY (`id`),
  ADD KEY `unidad_id` (`unidad_id`),
  ADD KEY `ruta_id` (`ruta_id`);

--
-- Indices de la tabla `horario`
--
ALTER TABLE `horario`
  ADD PRIMARY KEY (`id`),
  ADD KEY `recorrido_id` (`recorrido_id`);

--
-- Indices de la tabla `macrodistrito`
--
ALTER TABLE `macrodistrito`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_macrodistrito_nombre` (`nombre`);

--
-- Indices de la tabla `parada`
--
ALTER TABLE `parada`
  ADD PRIMARY KEY (`id`),
  ADD KEY `zona_id` (`zona_id`);

--
-- Indices de la tabla `recorrido`
--
ALTER TABLE `recorrido`
  ADD PRIMARY KEY (`id`),
  ADD KEY `ruta_id` (`ruta_id`);

--
-- Indices de la tabla `recorrido_parada`
--
ALTER TABLE `recorrido_parada`
  ADD PRIMARY KEY (`recorrido_id`,`parada_id`),
  ADD KEY `parada_id` (`parada_id`);

--
-- Indices de la tabla `rol`
--
ALTER TABLE `rol`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_rol_nombre` (`nombre`);

--
-- Indices de la tabla `ruta`
--
ALTER TABLE `ruta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `tipo_transporte_id` (`tipo_transporte_id`);

--
-- Indices de la tabla `tipo_transporte`
--
ALTER TABLE `tipo_transporte`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_tipo_transporte_nombre` (`nombre`);

--
-- Indices de la tabla `unidad`
--
ALTER TABLE `unidad`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_unidad_placa` (`placa`);

--
-- Indices de la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_usuario_correo` (`correo`),
  ADD KEY `rol_id` (`rol_id`);

--
-- Indices de la tabla `zona`
--
ALTER TABLE `zona`
  ADD PRIMARY KEY (`id`),
  ADD KEY `macrodistrito_id` (`macrodistrito_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `asignacion`
--
ALTER TABLE `asignacion`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `horario`
--
ALTER TABLE `horario`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `macrodistrito`
--
ALTER TABLE `macrodistrito`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `parada`
--
ALTER TABLE `parada`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `recorrido`
--
ALTER TABLE `recorrido`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `rol`
--
ALTER TABLE `rol`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `ruta`
--
ALTER TABLE `ruta`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `tipo_transporte`
--
ALTER TABLE `tipo_transporte`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `unidad`
--
ALTER TABLE `unidad`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `usuario`
--
ALTER TABLE `usuario`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `zona`
--
ALTER TABLE `zona`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `asignacion`
--
ALTER TABLE `asignacion`
  ADD CONSTRAINT `asignacion_ibfk_1` FOREIGN KEY (`unidad_id`) REFERENCES `unidad` (`id`),
  ADD CONSTRAINT `asignacion_ibfk_2` FOREIGN KEY (`ruta_id`) REFERENCES `ruta` (`id`);

--
-- Filtros para la tabla `horario`
--
ALTER TABLE `horario`
  ADD CONSTRAINT `horario_ibfk_1` FOREIGN KEY (`recorrido_id`) REFERENCES `recorrido` (`id`);

--
-- Filtros para la tabla `parada`
--
ALTER TABLE `parada`
  ADD CONSTRAINT `parada_ibfk_1` FOREIGN KEY (`zona_id`) REFERENCES `zona` (`id`);

--
-- Filtros para la tabla `recorrido`
--
ALTER TABLE `recorrido`
  ADD CONSTRAINT `recorrido_ibfk_1` FOREIGN KEY (`ruta_id`) REFERENCES `ruta` (`id`);

--
-- Filtros para la tabla `recorrido_parada`
--
ALTER TABLE `recorrido_parada`
  ADD CONSTRAINT `recorrido_parada_ibfk_1` FOREIGN KEY (`recorrido_id`) REFERENCES `recorrido` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `recorrido_parada_ibfk_2` FOREIGN KEY (`parada_id`) REFERENCES `parada` (`id`);

--
-- Filtros para la tabla `ruta`
--
ALTER TABLE `ruta`
  ADD CONSTRAINT `ruta_ibfk_1` FOREIGN KEY (`tipo_transporte_id`) REFERENCES `tipo_transporte` (`id`);

--
-- Filtros para la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD CONSTRAINT `usuario_ibfk_1` FOREIGN KEY (`rol_id`) REFERENCES `rol` (`id`);

--
-- Filtros para la tabla `zona`
--
ALTER TABLE `zona`
  ADD CONSTRAINT `zona_ibfk_1` FOREIGN KEY (`macrodistrito_id`) REFERENCES `macrodistrito` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
