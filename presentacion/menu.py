"""Menú principal de la aplicación (accesible únicamente tras autenticación)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from auxiliares.constantes import APP_NOMBRE
from auxiliares.mensajes import mostrar_advertencia, mostrar_error, mostrar_titulo
from auxiliares.opciones_menu import MENU_PRINCIPAL
from negocio import negocio_recordatorio
from presentacion.presentacion_actividad import menu_actividades
from presentacion.presentacion_agenda import menu_agendas, menu_planificacion
from presentacion.presentacion_categoria import menu_categorias
from presentacion.presentacion_comun import pausar
from presentacion.presentacion_evento import menu_eventos
from presentacion.presentacion_recordatorio import menu_recordatorios
from presentacion.presentacion_tarea import menu_tareas
from presentacion.presentacion_usuario import menu_usuarios

if TYPE_CHECKING:
    from negocio.negocio_usuario import UsuarioTipo as Usuario


def ejecutar_menu_principal(usuario: Usuario) -> None:
    """Despliega el menú principal para el usuario autenticado."""
    alertas = negocio_recordatorio.obtener_alertas_proximas(usuario.id)
    if alertas:
        mostrar_advertencia(
            f"Tienes {len(alertas)} recordatorio(s) pendiente(s) para las próximas 24 horas."
        )

    while True:
        mostrar_titulo(f"{APP_NOMBRE} | Sesión: {usuario.username} ({usuario.rol})")
        for codigo, texto in MENU_PRINCIPAL:
            if codigo == "8" and usuario.rol != "ADMIN":
                print("  [8] Mi perfil")
            else:
                print(f"  [{codigo}] {texto}")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            menu_agendas(usuario)
        elif opcion == "2":
            menu_categorias()
        elif opcion == "3":
            menu_actividades(usuario)
        elif opcion == "4":
            menu_eventos(usuario)
        elif opcion == "5":
            menu_tareas(usuario)
        elif opcion == "6":
            menu_recordatorios(usuario)
        elif opcion == "7":
            menu_planificacion(usuario)
        elif opcion == "8":
            menu_usuarios(usuario)
        elif opcion == "0":
            print("Sesión cerrada correctamente.")
            break
        else:
            mostrar_error("Opción no válida.")
            pausar()
