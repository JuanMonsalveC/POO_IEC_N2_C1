-- Script DDL: Creación de base de datos y tablas para Agenda Personal Inteligente
-- Motor objetivo: MySQL / MariaDB (WampServer)

CREATE DATABASE IF NOT EXISTS `agenda_inteligente`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE `agenda_inteligente`;

CREATE TABLE IF NOT EXISTS `usuario` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `nombre` VARCHAR(80) NOT NULL,
    `username` VARCHAR(30) NOT NULL UNIQUE,
    `correo` VARCHAR(120) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `rol` VARCHAR(20) NOT NULL DEFAULT 'USUARIO',
    `activo` TINYINT(1) NOT NULL DEFAULT 1,
    `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `agenda` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `nombre` VARCHAR(80) NOT NULL,
    `descripcion` VARCHAR(200) NOT NULL DEFAULT '',
    `usuario_id` INT NOT NULL,
    `activa` TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT `fk_agenda_usuario`
        FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `categoria` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `nombre` VARCHAR(60) NOT NULL UNIQUE,
    `descripcion` VARCHAR(200) NOT NULL DEFAULT '',
    `activa` TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `actividad` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `titulo` VARCHAR(120) NOT NULL,
    `descripcion` VARCHAR(255) NOT NULL DEFAULT '',
    `fecha` DATE NOT NULL,
    `hora` VARCHAR(5) NOT NULL,
    `prioridad` VARCHAR(20) NOT NULL DEFAULT 'MEDIA',
    `estado` VARCHAR(20) NOT NULL DEFAULT 'PENDIENTE',
    `tipo` VARCHAR(20) NOT NULL DEFAULT 'GENERAL',
    `patron_recurrencia` VARCHAR(20) NOT NULL DEFAULT 'NINGUNO',
    `agenda_id` INT NOT NULL,
    `categoria_id` INT NOT NULL,
    `activa` TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT `fk_actividad_agenda`
        FOREIGN KEY (`agenda_id`) REFERENCES `agenda` (`id`)
        ON DELETE CASCADE,
    CONSTRAINT `fk_actividad_categoria`
        FOREIGN KEY (`categoria_id`) REFERENCES `categoria` (`id`)
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `evento` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `actividad_id` INT NOT NULL UNIQUE,
    `ubicacion` VARCHAR(150) NOT NULL,
    `asistentes` VARCHAR(255) NOT NULL DEFAULT '',
    `asistencia_confirmada` TINYINT(1) NOT NULL DEFAULT 0,
    CONSTRAINT `fk_evento_actividad`
        FOREIGN KEY (`actividad_id`) REFERENCES `actividad` (`id`)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `tarea` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `actividad_id` INT NOT NULL UNIQUE,
    `porcentaje_avance` INT NOT NULL DEFAULT 0,
    `completada` TINYINT(1) NOT NULL DEFAULT 0,
    CONSTRAINT `fk_tarea_actividad`
        FOREIGN KEY (`actividad_id`) REFERENCES `actividad` (`id`)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `recordatorio` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `actividad_id` INT NOT NULL,
    `fecha_hora_alerta` DATETIME NOT NULL,
    `mensaje` VARCHAR(200) NOT NULL,
    `enviado` TINYINT(1) NOT NULL DEFAULT 0,
    `activo` TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT `fk_recordatorio_actividad`
        FOREIGN KEY (`actividad_id`) REFERENCES `actividad` (`id`)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
