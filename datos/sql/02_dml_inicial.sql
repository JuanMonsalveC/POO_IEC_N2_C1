-- Script DML: Datos iniciales para Agenda Personal Inteligente
USE `agenda_inteligente`;

INSERT IGNORE INTO `categoria` (`nombre`, `descripcion`, `activa`) VALUES
('Personal', 'Actividades personales y compromisos cotidianos', 1),
('Trabajo', 'Reuniones, entregas y tareas laborales', 1),
('Estudios', 'Clases, evaluaciones y proyectos académicos', 1),
('Salud', 'Controles médicos, deporte y bienestar', 1),
('Hogar', 'Trámites, compras y mantenimiento del hogar', 1);
