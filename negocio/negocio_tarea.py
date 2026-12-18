"""Lógica de negocio para la gestión y seguimiento de tareas."""

from auxiliares.validaciones import validar_porcentaje
from datos.modelos.tarea import Tarea
from datos.repositorio import repo_actividad, repo_tarea
from negocio.negocio_actividad import actualizar_actividad, crear_actividad


def crear_tarea(
    usuario_id: int,
    agenda_id: int,
    categoria_id: int,
    titulo: str,
    descripcion: str,
    fecha_str: str,
    hora_str: str,
    prioridad: str,
    patron_recurrencia: str,
    porcentaje_avance: str = "0",
) -> Tarea:
    """Crea una actividad de tipo TAREA con su porcentaje de avance inicial."""
    avance_ok = validar_porcentaje(porcentaje_avance)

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
        tipo="TAREA",
    )
    if avance_ok == 100:
        actividad.cambiar_estado("COMPLETADA")
        repo_actividad.guardar_actividad(actividad)
    elif avance_ok > 0:
        actividad.cambiar_estado("EN_PROGRESO")
        repo_actividad.guardar_actividad(actividad)

    tarea = Tarea(
        actividad=actividad,
        porcentaje_avance=avance_ok,
        completada=(avance_ok == 100),
    )
    return repo_tarea.guardar_tarea(tarea)


def listar_tareas_usuario(usuario_id: int) -> list[Tarea]:
    """Lista las tareas activas del usuario."""
    return repo_tarea.listar_tareas(usuario_id=usuario_id, solo_activos=True)


def buscar_tarea_usuario(tarea_id: int, usuario_id: int) -> Tarea:
    """Busca una tarea verificando propiedad del usuario y estado activo."""
    tarea = repo_tarea.buscar_tarea_por_id(tarea_id)
    if (
        tarea is None
        or not tarea.actividad.activa
        or tarea.actividad.agenda.usuario_id != usuario_id
    ):
        raise ValueError(f"No se encontró la tarea #{tarea_id} en tus agendas.")
    return tarea


def actualizar_tarea(
    tarea_id: int,
    usuario_id: int,
    titulo: str | None = None,
    fecha_str: str | None = None,
    hora_str: str | None = None,
    prioridad: str | None = None,
    porcentaje_avance: str | None = None,
) -> Tarea:
    """Actualiza datos de la tarea y sincroniza su estado de actividad."""
    tarea = buscar_tarea_usuario(tarea_id, usuario_id)
    actualizar_actividad(
        actividad_id=tarea.actividad_id,
        usuario_id=usuario_id,
        titulo=titulo,
        fecha_str=fecha_str,
        hora_str=hora_str,
        prioridad=prioridad,
    )
    if porcentaje_avance is not None and porcentaje_avance.strip():
        avance_ok = validar_porcentaje(porcentaje_avance)
        tarea.actualizar_avance(avance_ok)
        if avance_ok == 100:
            tarea.actividad.cambiar_estado("COMPLETADA")
        elif avance_ok > 0:
            tarea.actividad.cambiar_estado("EN_PROGRESO")
        else:
            tarea.actividad.cambiar_estado("PENDIENTE")
        repo_actividad.guardar_actividad(tarea.actividad)

    return repo_tarea.guardar_tarea(tarea)


def marcar_tarea_completada(tarea_id: int, usuario_id: int) -> Tarea:
    """Marca la tarea al 100% y actualiza el estado de su actividad."""
    tarea = buscar_tarea_usuario(tarea_id, usuario_id)
    tarea.marcar_completada()
    tarea.actividad.cambiar_estado("COMPLETADA")
    repo_actividad.guardar_actividad(tarea.actividad)
    return repo_tarea.guardar_tarea(tarea)


def deshabilitar_tarea(tarea_id: int, usuario_id: int) -> Tarea:
    """Deshabilita una tarea deshabilitando su actividad base."""
    tarea = buscar_tarea_usuario(tarea_id, usuario_id)
    repo_actividad.deshabilitar_actividad(tarea.actividad)
    return tarea
