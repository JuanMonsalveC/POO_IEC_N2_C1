"""Interfaz de consola para gestión CRUD de Agendas y Seguimiento."""

from __future__ import annotations

from typing import TYPE_CHECKING

from auxiliares.constantes import DIAS_PROXIMOS_POR_DEFECTO
from auxiliares.mensajes import mostrar_error, mostrar_exito, mostrar_titulo
from negocio import negocio_agenda
from presentacion.presentacion_comun import (
    imprimir_tabla,
    imprimir_tabla_actividades,
    leer_entero,
    pausar,
)

if TYPE_CHECKING:
    from negocio.negocio_usuario import UsuarioTipo as Usuario


def menu_agendas(usuario: Usuario) -> None:
    """Menú CRUD de agendas del usuario autenticado."""
    while True:
        mostrar_titulo("Gestión de Agendas")
        print("  [1] Listar mis agendas")
        print("  [2] Crear agenda")
        print("  [3] Actualizar agenda")
        print("  [4] Deshabilitar agenda")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            agendas = negocio_agenda.listar_agendas_usuario(usuario.id)
            imprimir_tabla(
                ["ID", "Nombre", "Descripción", "Actividades"],
                [[a.id, a.nombre, a.descripcion, a.contar_actividades()] for a in agendas],
            )
            pausar()
        elif opcion == "2":
            nombre = input("Nombre de la agenda: ")
            descripcion = input("Descripción (opcional): ")
            try:
                ag = negocio_agenda.crear_agenda(usuario, nombre, descripcion)
                mostrar_exito(f"Agenda '{ag.nombre}' (#{ag.id}) creada.")
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "3":
            aid = leer_entero("ID de agenda a actualizar: ")
            if aid is not None:
                nombre = input("Nuevo nombre (Enter para mantener): ")
                descripcion = input("Nueva descripción (Enter para mantener): ")
                try:
                    negocio_agenda.actualizar_agenda(aid, usuario.id, nombre, descripcion)
                    mostrar_exito("Agenda actualizada correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "4":
            aid = leer_entero("ID de agenda a deshabilitar: ")
            if aid is not None:
                try:
                    negocio_agenda.deshabilitar_agenda(aid, usuario.id)
                    mostrar_exito("Agenda deshabilitada.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()


def menu_planificacion(usuario: Usuario) -> None:
    """Menú de seguimiento: actividades pendientes, próximas y vencidas."""
    while True:
        mostrar_titulo("Planificación y Seguimiento")
        print("  [1] Ver actividades pendientes")
        print(f"  [2] Ver actividades próximas ({DIAS_PROXIMOS_POR_DEFECTO} días)")
        print("  [3] Ver actividades vencidas")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            imprimir_tabla_actividades(negocio_agenda.listado_pendientes(usuario.id))
            pausar()
        elif opcion == "2":
            imprimir_tabla_actividades(negocio_agenda.listado_proximas(usuario.id))
            pausar()
        elif opcion == "3":
            imprimir_tabla_actividades(negocio_agenda.listado_vencidas(usuario.id))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()
