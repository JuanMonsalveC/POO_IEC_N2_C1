"""Interfaz de autenticación (Login) y registro inicial con Maskpass."""

from __future__ import annotations

from typing import TYPE_CHECKING

import maskpass
from auxiliares.mensajes import (
    mostrar_error,
    mostrar_exito,
    mostrar_titulo,
)
from auxiliares.opciones_menu import MENU_LOGIN
from negocio import negocio_usuario
from presentacion.presentacion_comun import pausar

if TYPE_CHECKING:
    from negocio.negocio_usuario import UsuarioTipo as Usuario


def _iniciar_sesion() -> Usuario | None:
    """Solicita credenciales ocultando la contraseña con Maskpass."""
    mostrar_titulo("Inicio de Sesión")
    identificador = input("Usuario o correo: ").strip()
    password = maskpass.askpass(prompt="Contraseña: ", mask="*")
    try:
        usuario = negocio_usuario.autenticar_usuario(identificador, password)
        mostrar_exito(f"Bienvenido/a, {usuario.nombre} (@{usuario.username}).")
        return usuario
    except ValueError as exc:
        mostrar_error(str(exc))
        pausar()
        return None


def _registrar_usuario() -> None:
    """Permite registrar un nuevo usuario estándar desde la pantalla de acceso."""
    mostrar_titulo("Registro de Nuevo Usuario")
    nombre = input("Nombre completo: ")
    username = input("Nombre de usuario: ")
    correo = input("Correo electrónico: ")
    password = maskpass.askpass(prompt="Contraseña (mín. 6, letra y número): ", mask="*")
    confirmar = maskpass.askpass(prompt="Confirmar contraseña: ", mask="*")

    if password != confirmar:
        mostrar_error("Las contraseñas no coinciden.")
        pausar()
        return

    try:
        usuario = negocio_usuario.crear_usuario(
            nombre=nombre,
            username=username,
            correo=correo,
            password=password,
            rol="USUARIO",
        )
        mostrar_exito(
            f"Usuario '{usuario.username}' creado correctamente. Ya puedes iniciar sesión."
        )
    except ValueError as exc:
        mostrar_error(str(exc))
    pausar()


def ejecutar_login() -> Usuario | None:
    """Ciclo obligatorio de autenticación previo al menú principal."""
    while True:
        mostrar_titulo("Agenda Personal Inteligente - Acceso")
        for codigo, texto in MENU_LOGIN:
            print(f"  [{codigo}] {texto}")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            usuario = _iniciar_sesion()
            if usuario is not None:
                return usuario
        elif opcion == "2":
            _registrar_usuario()
        elif opcion == "0":
            return None
        else:
            mostrar_error("Opción no válida.")
            pausar()
