"""Lógica de negocio para agendas y seguimiento de planificación."""

from datetime import date, timedelta
from auxiliares.constantes import DIAS_PROXIMOS_POR_DEFECTO
from auxiliares.validaciones import validar_texto_no_vacio
from datos.modelos.actividad import Actividad
from datos.modelos.agenda import Agenda
from datos.modelos.usuario import Usuario
from datos.repositorio import repo_actividad, repo_agenda


def crear_agenda(usuario: Usuario, nombre: str, descripcion: str = "") -> Agenda:
    """Crea una nueva agenda para el usuario autenticado."""
    nombre_ok = validar_texto_no_vacio(nombre, "nombre de la agenda", min_len=2, max_len=80)
    desc_ok = (
        validar_texto_no_vacio(descripcion, "descripción", min_len=2, max_len=200)
        if descripcion.strip()
        else ""
    )
    agenda = Agenda(
        nombre=nombre_ok,
        descripcion=desc_ok,
        usuario=usuario,
        activa=True,
    )
    return repo_agenda.guardar_agenda(agenda)


def listar_agendas_usuario(usuario_id: int) -> list[Agenda]:
    """Lista las agendas activas de un usuario."""
    return repo_agenda.listar_agendas(usuario_id=usuario_id, solo_activas=True)


def buscar_agenda_usuario(agenda_id: int, usuario_id: int) -> Agenda:
    """Busca una agenda verificando que pertenezca al usuario."""
    agenda = repo_agenda.buscar_agenda_por_id(agenda_id)
    if agenda is None or not agenda.activa or agenda.usuario_id != usuario_id:
        raise ValueError(f"No se encontró la agenda #{agenda_id} para tu usuario.")
    return agenda


def actualizar_agenda(
    agenda_id: int, usuario_id: int, nombre: str | None = None, descripcion: str | None = None
) -> Agenda:
    """Actualiza nombre o descripción de una agenda del usuario."""
    agenda = buscar_agenda_usuario(agenda_id, usuario_id)
    if nombre is not None and nombre.strip():
        agenda.nombre = validar_texto_no_vacio(nombre, "nombre de la agenda", min_len=2, max_len=80)
    if descripcion is not None and descripcion.strip():
        agenda.descripcion = validar_texto_no_vacio(
            descripcion, "descripción", min_len=2, max_len=200
        )
    return repo_agenda.guardar_agenda(agenda)


def deshabilitar_agenda(agenda_id: int, usuario_id: int) -> Agenda:
    """Deshabilita una agenda si no es la última agenda activa del usuario."""
    agendas = listar_agendas_usuario(usuario_id)
    if len(agendas) <= 1:
        raise ValueError("Debe mantener al menos una agenda activa.")
    agenda = buscar_agenda_usuario(agenda_id, usuario_id)
    return repo_agenda.deshabilitar_agenda(agenda)


def listado_pendientes(usuario_id: int) -> list[Actividad]:
    """Retorna todas las actividades pendientes o en progreso del usuario."""
    return repo_actividad.listar_actividades_pendientes(usuario_id=usuario_id)


def listado_proximas(
    usuario_id: int, dias: int = DIAS_PROXIMOS_POR_DEFECTO
) -> list[Actividad]:
    """Retorna actividades próximas dentro de los siguientes N días."""
    hoy = date.today()
    limite = hoy + timedelta(days=dias)
    return repo_actividad.listar_actividades_proximas(
        fecha_inicio=hoy, fecha_fin=limite, usuario_id=usuario_id
    )


def listado_vencidas(usuario_id: int) -> list[Actividad]:
    """Retorna actividades no completadas cuya fecha ya expiró."""
    return repo_actividad.listar_actividades_vencidas(
        fecha_referencia=date.today(), usuario_id=usuario_id
    )
