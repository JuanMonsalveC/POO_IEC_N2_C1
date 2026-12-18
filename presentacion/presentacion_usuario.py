"""Interfaz de consola para gestión CRUD de Usuarios."""

from __future__ import annotations

from typing import TYPE_CHECKING

import maskpass
from auxiliares.constantes import ROLES_USUARIO
from auxiliares.mensajes import mostrar_error, mostrar_exito, mostrar_titulo
from negocio import negocio_usuario
from presentacion.presentacion_comun import imprimir_tabla, leer_entero, pausar

if TYPE_CHECKING:
    from negocio.negocio_usuario import UsuarioTipo as Usuario


def _menu_mi_perfil(usuario_actual: Usuario) -> None:
    """Permite a un usuario estándar ver y editar únicamente su propio perfil."""
    while True:
        mostrar_titulo("Mi Perfil")
        print("  [1] Ver mi perfil")
        print("  [2] Editar mi perfil")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            try:
                u = negocio_usuario.buscar_usuario(
                    usuario_actual.id, usuario_actual_id=usuario_actual.id
                )
                imprimir_tabla(
                    ["ID", "Nombre", "Username", "Correo", "Rol", "Estado"],
                    [[u.id, u.nombre, u.username, u.correo, u.rol, "Activo" if u.activo else "Deshabilitado"]],
                )
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "2":
            print("(Deje en blanco los campos que no desea modificar)")
            nombre = input("Nuevo nombre: ")
            correo = input("Nuevo correo: ")
            password = maskpass.askpass(prompt="Nueva contraseña (opcional): ", mask="*")
            try:
                u = negocio_usuario.actualizar_usuario(
                    usuario_actual.id,
                    nombre=nombre,
                    correo=correo,
                    password=password,
                    usuario_actual_id=usuario_actual.id,
                )
                usuario_actual.nombre = u.nombre
                usuario_actual.correo = u.correo
                mostrar_exito("Perfil actualizado correctamente.")
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()


def menu_usuarios(usuario_actual: Usuario) -> None:
    """Menú CRUD de usuarios para ADMIN o gestión de perfil propio para USUARIO."""
    if usuario_actual.rol != "ADMIN":
        _menu_mi_perfil(usuario_actual)
        return

    while True:
        mostrar_titulo("Gestión de Usuarios")
        print("  [1] Listar usuarios")
        print("  [2] Crear usuario")
        print("  [3] Buscar usuario por ID")
        print("  [4] Actualizar usuario")
        print("  [5] Deshabilitar usuario")
        print("  [6] Habilitar usuario")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            try:
                usuarios = negocio_usuario.listar_usuarios(
                    solo_activos=False, usuario_actual_id=usuario_actual.id
                )
                imprimir_tabla(
                    ["ID", "Nombre", "Username", "Correo", "Rol", "Estado"],
                    [
                        [
                            u.id,
                            u.nombre,
                            u.username,
                            u.correo,
                            u.rol,
                            "Activo" if u.activo else "Deshabilitado",
                        ]
                        for u in usuarios
                    ],
                )
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "2":
            nombre = input("Nombre completo: ")
            username = input("Username: ")
            correo = input("Correo: ")
            password = maskpass.askpass(prompt="Contraseña: ", mask="*")
            rol = input(f"Rol ({'/'.join(ROLES_USUARIO)}) [USUARIO]: ").strip() or "USUARIO"
            try:
                u = negocio_usuario.crear_usuario(
                    nombre,
                    username,
                    correo,
                    password,
                    rol,
                    usuario_actual_id=usuario_actual.id,
                )
                mostrar_exito(f"Usuario #{u.id} creado correctamente.")
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "3":
            uid = leer_entero("ID del usuario: ")
            if uid is not None:
                try:
                    u = negocio_usuario.buscar_usuario(
                        uid, usuario_actual_id=usuario_actual.id
                    )
                    imprimir_tabla(
                        ["ID", "Nombre", "Username", "Correo", "Rol", "Estado"],
                        [[u.id, u.nombre, u.username, u.correo, u.rol, "Activo" if u.activo else "Deshabilitado"]],
                    )
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "4":
            uid = leer_entero("ID del usuario a actualizar: ")
            if uid is not None:
                print("(Deje en blanco los campos que no desea modificar)")
                nombre = input("Nuevo nombre: ")
                correo = input("Nuevo correo: ")
                password = maskpass.askpass(prompt="Nueva contraseña (opcional): ", mask="*")
                rol = input(f"Nuevo rol ({'/'.join(ROLES_USUARIO)}): ")
                try:
                    u = negocio_usuario.actualizar_usuario(
                        uid,
                        nombre=nombre,
                        correo=correo,
                        password=password,
                        rol=rol,
                        usuario_actual_id=usuario_actual.id,
                    )
                    if u.id == usuario_actual.id:
                        usuario_actual.nombre = u.nombre
                        usuario_actual.correo = u.correo
                        usuario_actual.rol = u.rol
                    mostrar_exito("Usuario actualizado correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "5":
            uid = leer_entero("ID del usuario a deshabilitar: ")
            if uid is not None:
                try:
                    negocio_usuario.deshabilitar_usuario(uid, usuario_actual.id)
                    mostrar_exito("Usuario deshabilitado correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "6":
            uid = leer_entero("ID del usuario a habilitar: ")
            if uid is not None:
                try:
                    negocio_usuario.habilitar_usuario(uid, usuario_actual.id)
                    mostrar_exito("Usuario habilitado correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()
