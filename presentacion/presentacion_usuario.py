"""Interfaz de consola para gestión CRUD de Usuarios."""

import maskpass
from auxiliares.constantes import ROLES_USUARIO
from auxiliares.mensajes import mostrar_error, mostrar_exito, mostrar_titulo
from datos.modelos.usuario import Usuario
from negocio import negocio_usuario
from presentacion.presentacion_comun import imprimir_tabla, leer_entero, pausar


def menu_usuarios(usuario_actual: Usuario) -> None:
    """Menú CRUD de usuarios."""
    while True:
        mostrar_titulo("Gestión de Usuarios")
        print("  [1] Listar usuarios")
        print("  [2] Crear usuario")
        print("  [3] Buscar usuario por ID")
        print("  [4] Actualizar usuario")
        print("  [5] Deshabilitar usuario")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            usuarios = negocio_usuario.listar_usuarios(solo_activos=False)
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
            pausar()
        elif opcion == "2":
            nombre = input("Nombre completo: ")
            username = input("Username: ")
            correo = input("Correo: ")
            password = maskpass.askpass(prompt="Contraseña: ", mask="*")
            rol = input(f"Rol ({'/'.join(ROLES_USUARIO)}) [USUARIO]: ").strip() or "USUARIO"
            try:
                u = negocio_usuario.crear_usuario(nombre, username, correo, password, rol)
                mostrar_exito(f"Usuario #{u.id} creado correctamente.")
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "3":
            uid = leer_entero("ID del usuario: ")
            if uid is not None:
                try:
                    u = negocio_usuario.buscar_usuario(uid)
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
                    negocio_usuario.actualizar_usuario(uid, nombre, correo, password, rol)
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
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()
