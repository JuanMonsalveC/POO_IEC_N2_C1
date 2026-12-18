"""Lógica de negocio y seguridad (BCrypt) para la gestión de usuarios y login."""

import os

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
from datos.repositorio import repo_usuario

# Alias expuesto para type hints en la capa de presentación sin importar datos.
UsuarioTipo = Usuario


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


def _obtener_actor_activo(usuario_actual_id: int | None) -> Usuario:
    """Obtiene el usuario que ejecuta la operación y valida que esté activo."""
    if usuario_actual_id is None:
        raise ValueError("Se requiere identificar al usuario que realiza esta acción.")
    actor = repo_usuario.buscar_usuario_por_id(usuario_actual_id)
    if actor is None or not actor.esta_activo():
        raise ValueError("El usuario solicitante no existe o está deshabilitado.")
    return actor


def _requerir_admin(usuario_actual_id: int | None) -> Usuario:
    """Verifica que el usuario solicitante sea un administrador activo."""
    actor = _obtener_actor_activo(usuario_actual_id)
    if actor.rol != "ADMIN":
        raise ValueError("Permiso denegado: solo un administrador puede realizar esta acción.")
    return actor


def _contar_admins_activos() -> int:
    """Cuenta cuántos usuarios con rol ADMIN se encuentran activos."""
    return sum(
        1
        for u in repo_usuario.listar_usuarios(solo_activos=True)
        if u.rol == "ADMIN"
    )


def _guardar_nuevo_usuario(
    nombre: str,
    username: str,
    correo: str,
    password: str,
    rol: str = "USUARIO",
) -> Usuario:
    """Valida datos, cifra contraseña con BCrypt y registra el usuario con su agenda."""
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
    agenda_inicial = Agenda(
        nombre="Agenda Personal",
        descripcion="Agenda principal creada automáticamente",
        activa=True,
    )
    return repo_usuario.guardar_usuario_con_agenda(usuario, agenda_inicial)


def crear_usuario(
    nombre: str,
    username: str,
    correo: str,
    password: str,
    rol: str = "USUARIO",
    usuario_actual_id: int | None = None,
) -> Usuario:
    """Valida datos, permisos y registra un nuevo usuario (solo ADMIN crea roles privilegiados)."""
    rol_ok = validar_opcion_lista(rol, ROLES_USUARIO, "rol")
    if rol_ok == "ADMIN" or usuario_actual_id is not None:
        _requerir_admin(usuario_actual_id)
    return _guardar_nuevo_usuario(nombre, username, correo, password, rol_ok)


def listar_usuarios(
    solo_activos: bool = True,
    usuario_actual_id: int | None = None,
) -> list[Usuario]:
    """Retorna la lista de usuarios registrados (solo permitido para ADMIN)."""
    _requerir_admin(usuario_actual_id)
    return repo_usuario.listar_usuarios(solo_activos=solo_activos)


def buscar_usuario(
    usuario_id: int,
    usuario_actual_id: int | None = None,
) -> Usuario:
    """Obtiene un usuario por ID; un usuario estándar solo puede consultar su propio perfil."""
    actor = _obtener_actor_activo(usuario_actual_id)
    if actor.id != usuario_id and actor.rol != "ADMIN":
        raise ValueError("Permiso denegado: solo puedes consultar tu propio perfil.")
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
    usuario_actual_id: int | None = None,
) -> Usuario:
    """Actualiza los datos permitidos de un usuario validando permisos por rol."""
    actor = _obtener_actor_activo(usuario_actual_id)
    if actor.id != usuario_id and actor.rol != "ADMIN":
        raise ValueError("Permiso denegado: solo un administrador puede modificar a otros usuarios.")

    usuario = buscar_usuario(usuario_id, usuario_actual_id=actor.id)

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
        if actor.rol != "ADMIN":
            raise ValueError("Permiso denegado: no puedes cambiar el rol de un usuario.")
        rol_ok = validar_opcion_lista(rol, ROLES_USUARIO, "rol")
        if (
            usuario.rol == "ADMIN"
            and rol_ok != "ADMIN"
            and usuario.activo
            and _contar_admins_activos() <= 1
        ):
            raise ValueError("No puedes degradar al último administrador activo.")
        usuario.rol = rol_ok

    return repo_usuario.guardar_usuario(usuario)


def deshabilitar_usuario(usuario_id: int, usuario_actual_id: int) -> Usuario:
    """Deshabilita un usuario (solo ADMIN, no a sí mismo ni al último ADMIN activo)."""
    _requerir_admin(usuario_actual_id)
    if usuario_id == usuario_actual_id:
        raise ValueError("No puedes deshabilitar tu propio usuario mientras estás conectado.")
    usuario = buscar_usuario(usuario_id, usuario_actual_id=usuario_actual_id)
    if not usuario.activo:
        raise ValueError("El usuario ya se encuentra deshabilitado.")
    if usuario.rol == "ADMIN" and _contar_admins_activos() <= 1:
        raise ValueError("No puedes deshabilitar al último administrador activo.")
    return repo_usuario.deshabilitar_usuario(usuario)


def habilitar_usuario(usuario_id: int, usuario_actual_id: int) -> Usuario:
    """Reactiva un usuario deshabilitado (solo permitido para ADMIN)."""
    _requerir_admin(usuario_actual_id)
    usuario = buscar_usuario(usuario_id, usuario_actual_id=usuario_actual_id)
    if usuario.activo:
        raise ValueError("El usuario ya se encuentra habilitado.")
    return repo_usuario.habilitar_usuario(usuario)


def asegurar_usuario_admin_inicial() -> None:
    """Crea el usuario administrador inicial si no existen usuarios en la BD.

    Lee las credenciales desde las variables de entorno opcionales ADMIN_USER
    y ADMIN_PASSWORD (definidas en .env). Nunca imprime la contraseña.
    """
    if not repo_usuario.listar_usuarios(solo_activos=False):
        admin_user = os.getenv("ADMIN_USER", "admin").strip() or "admin"
        admin_password = os.getenv("ADMIN_PASSWORD", "Admin123")
        _guardar_nuevo_usuario(
            nombre="Juan Monsalve",
            username=admin_user,
            correo=f"{admin_user}@agenda.cl",
            password=admin_password,
            rol="ADMIN",
        )
