"""Lógica de negocio para actividades generales, reprogramación y recurrencia."""

from auxiliares.constantes import (
    ESTADOS_ACTIVIDAD,
    PATRONES_RECURRENCIA,
    PRIORIDADES,
    TIPOS_ACTIVIDAD,
)
from auxiliares.validaciones import (
    validar_fecha,
    validar_hora,
    validar_opcion_lista,
    validar_texto_no_vacio,
)
from datos.modelos.actividad import Actividad
from datos.repositorio import repo_actividad
from negocio.negocio_agenda import buscar_agenda_usuario
from negocio.negocio_categoria import buscar_categoria


def construir_actividad(
    usuario_id: int,
    agenda_id: int,
    categoria_id: int,
    titulo: str,
    descripcion: str,
    fecha_str: str,
    hora_str: str,
    prioridad: str = "MEDIA",
    patron_recurrencia: str = "NINGUNO",
    tipo: str = "GENERAL",
) -> Actividad:
    """Valida y construye una instancia de Actividad sin persistirla aún."""
    agenda = buscar_agenda_usuario(agenda_id, usuario_id)
    categoria = buscar_categoria(categoria_id)

    titulo_ok = validar_texto_no_vacio(titulo, "título", min_len=2, max_len=120)
    desc_ok = (
        validar_texto_no_vacio(descripcion, "descripción", min_len=2, max_len=255)
        if descripcion.strip()
        else ""
    )
    fecha_ok = validar_fecha(fecha_str, "fecha")
    hora_ok = validar_hora(hora_str, "hora")
    prioridad_ok = validar_opcion_lista(prioridad, PRIORIDADES, "prioridad")
    recurrencia_ok = validar_opcion_lista(
        patron_recurrencia, PATRONES_RECURRENCIA, "patrón de recurrencia"
    )
    tipo_ok = validar_opcion_lista(tipo, TIPOS_ACTIVIDAD, "tipo de actividad")

    return Actividad(
        titulo=titulo_ok,
        descripcion=desc_ok,
        fecha=fecha_ok,
        hora=hora_ok,
        prioridad=prioridad_ok,
        estado="PENDIENTE",
        tipo=tipo_ok,
        patron_recurrencia=recurrencia_ok,
        agenda=agenda,
        categoria=categoria,
        activa=True,
    )


def crear_actividad(
    usuario_id: int,
    agenda_id: int,
    categoria_id: int,
    titulo: str,
    descripcion: str,
    fecha_str: str,
    hora_str: str,
    prioridad: str = "MEDIA",
    patron_recurrencia: str = "NINGUNO",
    tipo: str = "GENERAL",
) -> Actividad:
    """Valida y crea una actividad asociada a una agenda y categoría."""
    actividad = construir_actividad(
        usuario_id=usuario_id,
        agenda_id=agenda_id,
        categoria_id=categoria_id,
        titulo=titulo,
        descripcion=descripcion,
        fecha_str=fecha_str,
        hora_str=hora_str,
        prioridad=prioridad,
        patron_recurrencia=patron_recurrencia,
        tipo=tipo,
    )
    return repo_actividad.guardar_actividad(actividad)


def listar_actividades_usuario(
    usuario_id: int, tipo: str | None = None
) -> list[Actividad]:
    """Lista las actividades activas del usuario."""
    return repo_actividad.listar_actividades(usuario_id=usuario_id, tipo=tipo)


def buscar_actividad_usuario(actividad_id: int, usuario_id: int) -> Actividad:
    """Busca una actividad verificando que pertenezca a una agenda del usuario."""
    actividad = repo_actividad.buscar_actividad_por_id(actividad_id)
    if (
        actividad is None
        or not actividad.activa
        or actividad.agenda.usuario_id != usuario_id
    ):
        raise ValueError(f"No se encontró la actividad #{actividad_id} en tus agendas.")
    return actividad


def buscar_actividades_por_titulo(titulo: str, usuario_id: int) -> list[Actividad]:
    """Busca actividades por coincidencia en título."""
    texto = validar_texto_no_vacio(titulo, "título a buscar", min_len=1, max_len=120)
    return repo_actividad.buscar_actividades_por_titulo(texto, usuario_id=usuario_id)


def actualizar_actividad(
    actividad_id: int,
    usuario_id: int,
    titulo: str | None = None,
    descripcion: str | None = None,
    fecha_str: str | None = None,
    hora_str: str | None = None,
    prioridad: str | None = None,
    estado: str | None = None,
    patron_recurrencia: str | None = None,
    categoria_id: int | None = None,
) -> Actividad:
    """Actualiza campos validados de una actividad existente."""
    actividad = buscar_actividad_usuario(actividad_id, usuario_id)

    if titulo is not None and titulo.strip():
        actividad.titulo = validar_texto_no_vacio(titulo, "título", min_len=2, max_len=120)
    if descripcion is not None and descripcion.strip():
        actividad.descripcion = validar_texto_no_vacio(
            descripcion, "descripción", min_len=2, max_len=255
        )
    if fecha_str is not None and fecha_str.strip():
        actividad.fecha = validar_fecha(fecha_str, "fecha")
    if hora_str is not None and hora_str.strip():
        actividad.hora = validar_hora(hora_str, "hora")
    if prioridad is not None and prioridad.strip():
        actividad.prioridad = validar_opcion_lista(prioridad, PRIORIDADES, "prioridad")
    if estado is not None and estado.strip():
        actividad.estado = validar_opcion_lista(estado, ESTADOS_ACTIVIDAD, "estado")
    if patron_recurrencia is not None and patron_recurrencia.strip():
        actividad.patron_recurrencia = validar_opcion_lista(
            patron_recurrencia, PATRONES_RECURRENCIA, "patrón de recurrencia"
        )
    if categoria_id is not None:
        actividad.categoria = buscar_categoria(categoria_id)

    return repo_actividad.guardar_actividad(actividad)


def reprogramar_actividad(
    actividad_id: int, usuario_id: int, nueva_fecha_str: str, nueva_hora_str: str
) -> Actividad:
    """Reprograma fecha y hora de una actividad."""
    actividad = buscar_actividad_usuario(actividad_id, usuario_id)
    nueva_fecha = validar_fecha(nueva_fecha_str, "nueva fecha")
    nueva_hora = validar_hora(nueva_hora_str, "nueva hora")
    actividad.reprogramar(nueva_fecha, nueva_hora)
    return repo_actividad.guardar_actividad(actividad)


def cambiar_estado_actividad(
    actividad_id: int, usuario_id: int, nuevo_estado: str
) -> tuple[Actividad, Actividad | None]:
    """Cambia estado y, si se completa una actividad recurrente, genera la siguiente."""
    actividad = buscar_actividad_usuario(actividad_id, usuario_id)
    estado_ok = validar_opcion_lista(nuevo_estado, ESTADOS_ACTIVIDAD, "estado")
    actividad.cambiar_estado(estado_ok)

    siguiente = None
    if estado_ok == "COMPLETADA" and actividad.patron_recurrencia != "NINGUNO":
        proxima_fecha = actividad.generar_siguiente_ocurrencia()
        if proxima_fecha is not None:
            siguiente = Actividad(
                titulo=actividad.titulo,
                descripcion=actividad.descripcion,
                fecha=proxima_fecha,
                hora=actividad.hora,
                prioridad=actividad.prioridad,
                estado="PENDIENTE",
                tipo=actividad.tipo,
                patron_recurrencia=actividad.patron_recurrencia,
                agenda=actividad.agenda,
                categoria=actividad.categoria,
                activa=True,
            )

    return repo_actividad.guardar_actividad_con_siguiente(actividad, siguiente)


def deshabilitar_actividad(actividad_id: int, usuario_id: int) -> Actividad:
    """Deshabilita lógicamente una actividad."""
    actividad = buscar_actividad_usuario(actividad_id, usuario_id)
    return repo_actividad.deshabilitar_actividad(actividad)
