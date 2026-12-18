"""Lógica de negocio para la gestión de eventos."""

from auxiliares.validaciones import validar_texto_no_vacio
from datos.modelos.evento import Evento
from datos.repositorio import repo_actividad, repo_evento
from negocio.negocio_actividad import actualizar_actividad, crear_actividad


def crear_evento(
    usuario_id: int,
    agenda_id: int,
    categoria_id: int,
    titulo: str,
    descripcion: str,
    fecha_str: str,
    hora_str: str,
    prioridad: str,
    patron_recurrencia: str,
    ubicacion: str,
    asistentes: str = "",
) -> Evento:
    """Crea una actividad de tipo EVENTO y su detalle de Evento."""
    ubicacion_ok = validar_texto_no_vacio(ubicacion, "ubicación", min_len=2, max_len=150)
    asistentes_ok = (
        validar_texto_no_vacio(asistentes, "asistentes", min_len=2, max_len=255)
        if asistentes.strip()
        else ""
    )

    actividad = crear_actividad(
        usuario_id=usuario_id,
        agenda_id=agenda_id,
        categoria_id=categoria_id,
        titulo=titulo,
        descripcion=descripcion,
        fecha_str=fecha_str,
        hora_str=hora_str,
        prioridad=prioridad,
        patron_recurrencia=patron_recurrencia,
        tipo="EVENTO",
    )
    evento = Evento(
        actividad=actividad,
        ubicacion=ubicacion_ok,
        asistentes=asistentes_ok,
        asistencia_confirmada=False,
    )
    return repo_evento.guardar_evento(evento)


def listar_eventos_usuario(usuario_id: int) -> list[Evento]:
    """Lista los eventos activos del usuario."""
    return repo_evento.listar_eventos(usuario_id=usuario_id, solo_activos=True)


def buscar_evento_usuario(evento_id: int, usuario_id: int) -> Evento:
    """Busca un evento verificando propiedad del usuario y estado activo."""
    evento = repo_evento.buscar_evento_por_id(evento_id)
    if (
        evento is None
        or not evento.actividad.activa
        or evento.actividad.agenda.usuario_id != usuario_id
    ):
        raise ValueError(f"No se encontró el evento #{evento_id} en tus agendas.")
    return evento


def buscar_eventos_por_ubicacion(ubicacion: str, usuario_id: int) -> list[Evento]:
    """Busca eventos por ubicación."""
    texto = validar_texto_no_vacio(ubicacion, "ubicación a buscar", min_len=1, max_len=150)
    return repo_evento.buscar_eventos_por_ubicacion(texto, usuario_id=usuario_id)


def actualizar_evento(
    evento_id: int,
    usuario_id: int,
    titulo: str | None = None,
    fecha_str: str | None = None,
    hora_str: str | None = None,
    prioridad: str | None = None,
    ubicacion: str | None = None,
    asistentes: str | None = None,
) -> Evento:
    """Actualiza los datos de un evento y su actividad asociada."""
    evento = buscar_evento_usuario(evento_id, usuario_id)
    actualizar_actividad(
        actividad_id=evento.actividad_id,
        usuario_id=usuario_id,
        titulo=titulo,
        fecha_str=fecha_str,
        hora_str=hora_str,
        prioridad=prioridad,
    )
    if ubicacion is not None and ubicacion.strip():
        evento.ubicacion = validar_texto_no_vacio(
            ubicacion, "ubicación", min_len=2, max_len=150
        )
    if asistentes is not None and asistentes.strip():
        evento.asistentes = validar_texto_no_vacio(
            asistentes, "asistentes", min_len=2, max_len=255
        )
    return repo_evento.guardar_evento(evento)


def confirmar_asistencia_evento(
    evento_id: int, usuario_id: int, asistentes: str | None = None
) -> Evento:
    """Confirma asistencia a un evento."""
    evento = buscar_evento_usuario(evento_id, usuario_id)
    asistentes_ok = None
    if asistentes is not None and asistentes.strip():
        asistentes_ok = validar_texto_no_vacio(
            asistentes, "asistentes", min_len=2, max_len=255
        )
    evento.confirmar_asistencia(asistentes_ok)
    return repo_evento.guardar_evento(evento)


def deshabilitar_evento(evento_id: int, usuario_id: int) -> Evento:
    """Deshabilita un evento deshabilitando su actividad base."""
    evento = buscar_evento_usuario(evento_id, usuario_id)
    repo_actividad.deshabilitar_actividad(evento.actividad)
    return evento
