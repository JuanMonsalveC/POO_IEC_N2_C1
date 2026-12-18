"""Paquete de modelos ORM Peewee."""

from datos.modelos.usuario import Usuario
from datos.modelos.agenda import Agenda
from datos.modelos.categoria import Categoria
from datos.modelos.actividad import Actividad
from datos.modelos.evento import Evento
from datos.modelos.tarea import Tarea
from datos.modelos.recordatorio import Recordatorio

TODOS_LOS_MODELOS = [
    Usuario,
    Agenda,
    Categoria,
    Actividad,
    Evento,
    Tarea,
    Recordatorio,
]

__all__ = [
    "Usuario",
    "Agenda",
    "Categoria",
    "Actividad",
    "Evento",
    "Tarea",
    "Recordatorio",
    "TODOS_LOS_MODELOS",
]
