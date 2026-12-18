"""Repositorio de funciones para la entidad Recordatorio."""

from datetime import datetime
from datos.modelos.actividad import Actividad
from datos.modelos.agenda import Agenda
from datos.modelos.recordatorio import Recordatorio


def guardar_recordatorio(recordatorio: Recordatorio) -> Recordatorio:
    """Guarda o actualiza un recordatorio usando save()."""
    recordatorio.save()
    return recordatorio


def listar_recordatorios(
    actividad_id: int | None = None,
    usuario_id: int | None = None,
    solo_activos: bool = True,
) -> list[Recordatorio]:
    """Lista recordatorios filtrando opcionalmente por actividad y usuario."""
    query = Recordatorio.select().join(Actividad).join(Agenda)
    if solo_activos:
        query = query.where(Recordatorio.activo == True)
    if actividad_id is not None:
        query = query.where(Recordatorio.actividad == actividad_id)
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Recordatorio.fecha_hora_alerta))


def buscar_recordatorio_por_id(recordatorio_id: int) -> Recordatorio | None:
    """Busca un recordatorio por su ID."""
    return Recordatorio.get_or_none(Recordatorio.id == recordatorio_id)


def listar_recordatorios_proximos(
    ahora: datetime, limite: datetime, usuario_id: int | None = None
) -> list[Recordatorio]:
    """Retorna recordatorios pendientes dentro de la ventana de tiempo indicada."""
    query = (
        Recordatorio.select()
        .join(Actividad)
        .join(Agenda)
        .where(
            (Recordatorio.activo == True)
            & (Recordatorio.enviado == False)
            & (Recordatorio.fecha_hora_alerta >= ahora)
            & (Recordatorio.fecha_hora_alerta <= limite)
        )
    )
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Recordatorio.fecha_hora_alerta))


def deshabilitar_recordatorio(recordatorio: Recordatorio) -> Recordatorio:
    """Deshabilita lógicamente un recordatorio."""
    recordatorio.activo = False
    recordatorio.save()
    return recordatorio
