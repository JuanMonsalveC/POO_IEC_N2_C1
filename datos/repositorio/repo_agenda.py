"""Repositorio de funciones para la entidad Agenda."""

from datos.modelos.agenda import Agenda


def guardar_agenda(agenda: Agenda) -> Agenda:
    """Guarda o actualiza una agenda en la base de datos usando save()."""
    agenda.save()
    return agenda


def listar_agendas(
    usuario_id: int | None = None, solo_activas: bool = True
) -> list[Agenda]:
    """Retorna las agendas filtradas opcionalmente por usuario y estado activo."""
    query = Agenda.select().order_by(Agenda.id)
    if solo_activas:
        query = query.where(Agenda.activa == True)
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query)


def buscar_agenda_por_id(agenda_id: int) -> Agenda | None:
    """Busca una agenda por su ID."""
    return Agenda.get_or_none(Agenda.id == agenda_id)


def buscar_agendas_por_nombre(
    nombre: str, usuario_id: int | None = None
) -> list[Agenda]:
    """Busca agendas cuyo nombre coincida parcialmente."""
    query = Agenda.select().where(
        (Agenda.activa == True) & (Agenda.nombre.contains(nombre.strip()))
    )
    if usuario_id is not None:
        query = query.where(Agenda.usuario == usuario_id)
    return list(query.order_by(Agenda.id))


def deshabilitar_agenda(agenda: Agenda) -> Agenda:
    """Deshabilita lógicamente una agenda."""
    agenda.activa = False
    agenda.save()
    return agenda
