"""Repositorio de funciones para la entidad Actividad."""

from datetime import date
from datos.conexion import db
from datos.modelos.actividad import Actividad
from datos.modelos.agenda import Agenda


def guardar_actividad(actividad: Actividad) -> Actividad:
    """Guarda o actualiza una actividad usando save()."""
    actividad.save()
    return actividad


def guardar_actividad_con_siguiente(
    actividad: Actividad, siguiente: Actividad | None
) -> tuple[Actividad, Actividad | None]:
    """Guarda una actividad y, si aplica, su siguiente ocurrencia de forma atómica."""
    with db.atomic():
        actividad.save()
        if siguiente is not None:
            siguiente.save()
    return actividad, siguiente


def listar_actividades(
    agenda_id: int | None = None,
    usuario_id: int | None = None,
    tipo: str | None = None,
    solo_activas: bool = True,
) -> list[Actividad]:
    """Lista actividades con filtros opcionales por agenda, usuario, tipo y estado activo."""
    query = Actividad.select().join(Agenda)
    if solo_activas:
        query = query.where(Actividad.activa == True)
    if agenda_id is not None:
        query = query.where(Actividad.agenda == agenda_id)
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    if tipo is not None:
        query = query.where(Actividad.tipo == tipo)
    return list(query.order_by(Actividad.fecha, Actividad.hora))


def buscar_actividad_por_id(actividad_id: int) -> Actividad | None:
    """Busca una actividad por su ID."""
    return Actividad.get_or_none(Actividad.id == actividad_id)


def buscar_actividades_por_titulo(
    titulo: str, usuario_id: int | None = None
) -> list[Actividad]:
    """Busca actividades activas cuyo título contenga el texto indicado."""
    query = (
        Actividad.select()
        .join(Agenda)
        .where((Actividad.activa == True) & (Actividad.titulo.contains(titulo.strip())))
    )
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Actividad.fecha, Actividad.hora))


def listar_actividades_pendientes(usuario_id: int | None = None) -> list[Actividad]:
    """Retorna actividades activas en estado PENDIENTE o EN_PROGRESO."""
    query = (
        Actividad.select()
        .join(Agenda)
        .where(
            (Actividad.activa == True)
            & (Actividad.estado.in_(["PENDIENTE", "EN_PROGRESO"]))
        )
    )
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Actividad.fecha, Actividad.hora))


def listar_actividades_proximas(
    fecha_inicio: date, fecha_fin: date, usuario_id: int | None = None
) -> list[Actividad]:
    """Retorna actividades pendientes dentro de un rango de fechas próximo."""
    query = (
        Actividad.select()
        .join(Agenda)
        .where(
            (Actividad.activa == True)
            & (Actividad.estado.in_(["PENDIENTE", "EN_PROGRESO"]))
            & (Actividad.fecha >= fecha_inicio)
            & (Actividad.fecha <= fecha_fin)
        )
    )
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Actividad.fecha, Actividad.hora))


def listar_actividades_vencidas(
    fecha_referencia: date, usuario_id: int | None = None
) -> list[Actividad]:
    """Retorna actividades no completadas cuya fecha ya pasó."""
    query = (
        Actividad.select()
        .join(Agenda)
        .where(
            (Actividad.activa == True)
            & (Actividad.estado.in_(["PENDIENTE", "EN_PROGRESO"]))
            & (Actividad.fecha < fecha_referencia)
        )
    )
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Actividad.fecha, Actividad.hora))


def deshabilitar_actividad(actividad: Actividad) -> Actividad:
    """Deshabilita lógicamente una actividad."""
    actividad.activa = False
    actividad.save()
    return actividad
