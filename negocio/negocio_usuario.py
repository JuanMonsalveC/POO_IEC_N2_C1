"""Lógica de negocio y seguridad (BCrypt) para la gestión de usuarios y login."""

import bcrypt
from auxiliares.constantes import ROLES_USUARIO
from auxiliares.validaciones import (
    validar_correo,
    validar_nombre_persona,
    validar_opcion_lista,
    validar_password,
    validar_username,
)
from datos.modelos.agenda import Agenda
from datos.modelos.usuario import Usuario
from datos.repositorio import repo_agenda, repo_usuario


def hashear_password(password: str) -> str:
    """Genera un hash BCrypt seguro para la contraseña."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verificar_password(password: str, password_hash: str) -> bool:
    """Compara una contraseña en texto plano contra su hash BCrypt."""
    if not password or not password_hash:
        return False
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"), password_hash.encode("utf-8")
        )
    except ValueError:
        return False


def autenticar_usuario(identificador: str, password: str) -> Usuario:
    """Valida credenciales de usuario (username o correo + contraseña)."""
    if not identificador or not identificador.strip():
        raise ValueError("Debe ingresar su nombre de usuario o correo.")
    if not password:
        raise ValueError("Debe ingresar su contraseña.")

    limpio = identificador.strip().lower()
    usuario = repo_usuario.buscar_usuario_por_username(limpio)
    if usuario is None:
        usuario = repo_usuario.buscar_usuario_por_correo(limpio)

    if usuario is None:
        raise ValueError("Credenciales inválidas.")
    if not usuario.esta_activo():
        raise ValueError("El usuario se encuentra deshabilitado. Contacte al administrador.")
    if not verificar_password(password, usuario.password_hash):
        raise ValueError("Credenciales inválidas.")

    return usuario


def crear_usuario(
    nombre: str,
    username: str,
    correo: str,
    password: str,
    rol: str = "USUARIO",
) -> Usuario:
    """Valida datos, cifra contraseña con BCrypt y registra un nuevo usuario."""
    nombre_ok = validar_nombre_persona(nombre, "nombre")
    username_ok = validar_username(username)
    correo_ok = validar_correo(correo)
    password_ok = validar_password(password)
    rol_ok = validar_opcion_lista(rol, ROLES_USUARIO, "rol")

    if repo_usuario.buscar_usuario_por_username(username_ok) is not None:
        raise ValueError(f"El nombre de usuario '{username_ok}' ya está registrado.")
    if repo_usuario.buscar_usuario_por_correo(correo_ok) is not None:
        raise ValueError(f"El correo '{correo_ok}' ya está registrado.")

    usuario = Usuario(
        nombre=nombre_ok,
        username=username_ok,
        correo=correo_ok,
        password_hash=hashear_password(password_ok),
        rol=rol_ok,
        activo=True,
    )
    repo_usuario.guardar_usuario(usuario)

    agenda_inicial = Agenda(
        nombre="Agenda Personal",
        descripcion="Agenda principal creada automáticamente",
        usuario=usuario,
        activa=True,
    )
    repo_agenda.guardar_agenda(agenda_inicial)
    return usuario


def listar_usuarios(solo_activos: bool = True) -> list[Usuario]:
    """Retorna la lista de usuarios registrados."""
    return repo_usuario.listar_usuarios(solo_activos=solo_activos)


def buscar_usuario(usuario_id: int) -> Usuario:
    """Obtiene un usuario por ID o lanza error si no existe."""
    usuario = repo_usuario.buscar_usuario_por_id(usuario_id)
    if usuario is None:
        raise ValueError(f"No existe un usuario con ID {usuario_id}.")
    return usuario


def actualizar_usuario(
    usuario_id: int,
    nombre: str | None = None,
    correo: str | None = None,
    password: str | None = None,
    rol: str | None = None,
) -> Usuario:
    """Actualiza los datos permitidos de un usuario existente."""
    usuario = buscar_usuario(usuario_id)

    if nombre is not None and nombre.strip():
        usuario.nombre = validar_nombre_persona(nombre, "nombre")
    if correo is not None and correo.strip():
        correo_ok = validar_correo(correo)
        existente = repo_usuario.buscar_usuario_por_correo(correo_ok)
        if existente is not None and existente.id != usuario.id:
            raise ValueError(f"El correo '{correo_ok}' ya pertenece a otro usuario.")
        usuario.correo = correo_ok
    if password is not None and password != "":
        password_ok = validar_password(password)
        usuario.password_hash = hashear_password(password_ok)
    if rol is not None and rol.strip():
        usuario.rol = validar_opcion_lista(rol, ROLES_USUARIO, "rol")

    return repo_usuario.guardar_usuario(usuario)


def deshabilitar_usuario(usuario_id: int, usuario_actual_id: int) -> Usuario:
    """Deshabilita un usuario evitando que el usuario actual se deshabilite a sí mismo."""
    if usuario_id == usuario_actual_id:
        raise ValueError("No puedes deshabilitar tu propio usuario mientras estás conectado.")
    usuario = buscar_usuario(usuario_id)
    if not usuario.activo:
        raise ValueError("El usuario ya se encuentra deshabilitado.")
    return repo_usuario.deshabilitar_usuario(usuario)


def asegurar_usuario_admin_inicial() -> None:
    """Crea un usuario administrador por defecto si no existen usuarios en la BD."""
    if not repo_usuario.listar_usuarios(solo_activos=False):
        crear_usuario(
            nombre="Juan Monsalve",
            username="admin",
            correo="admin@agenda.cl",
            password="Admin123",
            rol="ADMIN",
        )
