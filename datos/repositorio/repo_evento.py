"""Repositorio de funciones para la entidad Evento."""

from datos.modelos.actividad import Actividad
from datos.modelos.agenda import Agenda
from datos.modelos.evento import Evento


def guardar_evento(evento: Evento) -> Evento:
    """Guarda o actualiza un evento usando save()."""
    evento.save()
    return evento


def listar_eventos(
    usuario_id: int | None = None, solo_activos: bool = True
) -> list[Evento]:
    """Lista los eventos asociados a actividades activas."""
    query = Evento.select().join(Actividad).join(Agenda)
    if solo_activos:
        query = query.where(Actividad.activa == True)
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Actividad.fecha, Actividad.hora))


def buscar_evento_por_id(evento_id: int) -> Evento | None:
    """Busca un evento por su ID."""
    return Evento.get_or_none(Evento.id == evento_id)


def buscar_evento_por_actividad(actividad_id: int) -> Evento | None:
    """Busca un evento por el ID de su actividad asociada."""
    return Evento.get_or_none(Evento.actividad == actividad_id)


def buscar_eventos_por_ubicacion(
    ubicacion: str, usuario_id: int | None = None
) -> list[Evento]:
    """Busca eventos por coincidencia parcial en ubicación."""
    query = (
        Evento.select()
        .join(Actividad)
        .join(Agenda)
        .where(
            (Actividad.activa == True)
            & (Evento.ubicacion.contains(ubicacion.strip()))
        )
    )
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Actividad.fecha, Actividad.hora))
