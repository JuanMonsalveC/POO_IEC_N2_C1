"""Lógica de negocio para recordatorios y alertas de actividades."""

from datetime import datetime, timedelta
from auxiliares.constantes import HORAS_ALERTA_PROXIMA_DEFECTO
from auxiliares.validaciones import validar_fecha_hora, validar_texto_no_vacio
from datos.modelos.recordatorio import Recordatorio
from datos.repositorio import repo_recordatorio
from negocio.negocio_actividad import buscar_actividad_usuario


def crear_recordatorio(
    usuario_id: int,
    actividad_id: int,
    fecha_hora_str: str,
    mensaje: str,
) -> Recordatorio:
    """Valida y registra un recordatorio para una actividad del usuario."""
    actividad = buscar_actividad_usuario(actividad_id, usuario_id)
    fecha_hora = validar_fecha_hora(fecha_hora_str, "fecha y hora de alerta")
    mensaje_ok = validar_texto_no_vacio(mensaje, "mensaje", min_len=2, max_len=200)

    recordatorio = Recordatorio(
        actividad=actividad,
        fecha_hora_alerta=fecha_hora,
        mensaje=mensaje_ok,
        enviado=False,
        activo=True,
    )
    return repo_recordatorio.guardar_recordatorio(recordatorio)


def listar_recordatorios_usuario(usuario_id: int) -> list[Recordatorio]:
    """Lista los recordatorios activos del usuario."""
    return repo_recordatorio.listar_recordatorios(
        usuario_id=usuario_id, solo_activos=True
    )


def buscar_recordatorio_usuario(
    recordatorio_id: int, usuario_id: int
) -> Recordatorio:
    """Busca un recordatorio verificando que pertenezca al usuario."""
    rec = repo_recordatorio.buscar_recordatorio_por_id(recordatorio_id)
    if (
        rec is None
        or not rec.activo
        or rec.actividad.agenda.usuario_id != usuario_id
    ):
        raise ValueError(f"No se encontró el recordatorio #{recordatorio_id}.")
    return rec


def actualizar_recordatorio(
    recordatorio_id: int,
    usuario_id: int,
    fecha_hora_str: str | None = None,
    mensaje: str | None = None,
) -> Recordatorio:
    """Actualiza fecha/hora o mensaje de un recordatorio."""
    rec = buscar_recordatorio_usuario(recordatorio_id, usuario_id)
    if fecha_hora_str is not None and fecha_hora_str.strip():
        rec.fecha_hora_alerta = validar_fecha_hora(
            fecha_hora_str, "fecha y hora de alerta"
        )
        rec.enviado = False
    if mensaje is not None and mensaje.strip():
        rec.mensaje = validar_texto_no_vacio(mensaje, "mensaje", min_len=2, max_len=200)
    return repo_recordatorio.guardar_recordatorio(rec)


def marcar_recordatorio_enviado(
    recordatorio_id: int, usuario_id: int
) -> Recordatorio:
    """Marca un recordatorio como enviado/atendido."""
    rec = buscar_recordatorio_usuario(recordatorio_id, usuario_id)
    rec.marcar_enviado()
    return repo_recordatorio.guardar_recordatorio(rec)


def obtener_alertas_proximas(
    usuario_id: int, horas: int = HORAS_ALERTA_PROXIMA_DEFECTO
) -> list[Recordatorio]:
    """Retorna recordatorios pendientes en las próximas N horas."""
    ahora = datetime.now()
    limite = ahora + timedelta(hours=horas)
    return repo_recordatorio.listar_recordatorios_proximos(
        ahora=ahora, limite=limite, usuario_id=usuario_id
    )


def deshabilitar_recordatorio(recordatorio_id: int, usuario_id: int) -> Recordatorio:
    """Deshabilita un recordatorio."""
    rec = buscar_recordatorio_usuario(recordatorio_id, usuario_id)
    return repo_recordatorio.deshabilitar_recordatorio(rec)
