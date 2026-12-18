"""Repositorio de funciones para la entidad Tarea."""

from datos.conexion import db
from datos.modelos.actividad import Actividad
from datos.modelos.agenda import Agenda
from datos.modelos.tarea import Tarea


def guardar_tarea(tarea: Tarea) -> Tarea:
    """Guarda o actualiza una tarea usando save()."""
    tarea.save()
    return tarea


def guardar_tarea_con_actividad(actividad: Actividad, tarea: Tarea) -> Tarea:
    """Guarda la actividad base y su detalle de tarea en una transacción atómica."""
    with db.atomic():
        actividad.save()
        tarea.actividad = actividad
        tarea.save()
    return tarea


def deshabilitar_tarea_con_actividad(tarea: Tarea) -> Tarea:
    """Deshabilita lógicamente una tarea y su actividad base en una transacción."""
    with db.atomic():
        tarea.actividad.activa = False
        tarea.actividad.save()
    return tarea


def listar_tareas(
    usuario_id: int | None = None, solo_activos: bool = True
) -> list[Tarea]:
    """Lista las tareas asociadas a actividades activas."""
    query = Tarea.select().join(Actividad).join(Agenda)
    if solo_activos:
        query = query.where(Actividad.activa == True)
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Actividad.fecha, Actividad.hora))


def buscar_tarea_por_id(tarea_id: int) -> Tarea | None:
    """Busca una tarea por su ID."""
    return Tarea.get_or_none(Tarea.id == tarea_id)


def buscar_tarea_por_actividad(actividad_id: int) -> Tarea | None:
    """Busca una tarea por el ID de su actividad asociada."""
    return Tarea.get_or_none(Tarea.actividad == actividad_id)


def listar_tareas_pendientes(usuario_id: int | None = None) -> list[Tarea]:
    """Retorna tareas no completadas."""
    query = (
        Tarea.select()
        .join(Actividad)
        .join(Agenda)
        .where((Actividad.activa == True) & (Tarea.completada == False))
    )
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Actividad.fecha, Actividad.hora))
