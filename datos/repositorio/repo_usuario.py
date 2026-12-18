"""Repositorio de funciones para la entidad Usuario."""

from datos.conexion import db
from datos.modelos.agenda import Agenda
from datos.modelos.usuario import Usuario


def guardar_usuario(usuario: Usuario) -> Usuario:
    """Guarda o actualiza un usuario en la base de datos usando save()."""
    usuario.save()
    return usuario


def guardar_usuario_con_agenda(usuario: Usuario, agenda: Agenda) -> Usuario:
    """Guarda un usuario y su agenda inicial dentro de una transacción atómica."""
    with db.atomic():
        usuario.save()
        agenda.usuario = usuario
        agenda.save()
    return usuario


def listar_usuarios(solo_activos: bool = True) -> list[Usuario]:
    """Retorna el listado de usuarios ordenados por ID."""
    query = Usuario.select().order_by(Usuario.id)
    if solo_activos:
        query = query.where(Usuario.activo == True)
    return list(query)


def buscar_usuario_por_id(usuario_id: int) -> Usuario | None:
    """Busca un usuario por su ID."""
    return Usuario.get_or_none(Usuario.id == usuario_id)


def buscar_usuario_por_username(username: str) -> Usuario | None:
    """Busca un usuario por su nombre de usuario."""
    return Usuario.get_or_none(Usuario.username == username.strip().lower())


def buscar_usuario_por_correo(correo: str) -> Usuario | None:
    """Busca un usuario por su correo electrónico."""
    return Usuario.get_or_none(Usuario.correo == correo.strip().lower())


def deshabilitar_usuario(usuario: Usuario) -> Usuario:
    """Deshabilita lógicamente un usuario mediante save()."""
    usuario.activo = False
    usuario.save()
    return usuario


def habilitar_usuario(usuario: Usuario) -> Usuario:
    """Reactiva lógicamente un usuario deshabilitado mediante save()."""
    usuario.activo = True
    usuario.save()
    return usuario
