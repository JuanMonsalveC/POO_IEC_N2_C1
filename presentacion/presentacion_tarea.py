"""Interfaz de consola para gestión CRUD de Tareas."""

from __future__ import annotations

from typing import TYPE_CHECKING

from auxiliares.constantes import PATRONES_RECURRENCIA, PRIORIDADES
from auxiliares.mensajes import mostrar_error, mostrar_exito, mostrar_titulo
from negocio import negocio_tarea
from presentacion.presentacion_comun import (
    imprimir_tabla,
    leer_entero,
    pausar,
    seleccionar_agenda,
    seleccionar_categoria,
)

if TYPE_CHECKING:
    from negocio.negocio_usuario import UsuarioTipo as Usuario


def _imprimir_tareas(tareas: list) -> None:
    imprimir_tabla(
        ["ID", "Título", "Fecha", "Hora", "Prioridad", "Avance %", "Completada", "Estado"],
        [
            [
                t.id,
                t.actividad.titulo,
                str(t.actividad.fecha),
                t.actividad.hora,
                t.actividad.prioridad,
                f"{t.porcentaje_avance}%",
                "Sí" if t.completada else "No",
                t.actividad.estado,
            ]
            for t in tareas
        ],
    )


def menu_tareas(usuario: Usuario) -> None:
    """Menú CRUD y seguimiento de avance de tareas."""
    while True:
        mostrar_titulo("Gestión de Tareas")
        print("  [1] Listar tareas")
        print("  [2] Crear tarea")
        print("  [3] Actualizar tarea / porcentaje de avance")
        print("  [4] Marcar tarea como completada (100%)")
        print("  [5] Eliminar (deshabilitar) tarea")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            _imprimir_tareas(negocio_tarea.listar_tareas_usuario(usuario.id))
            pausar()
        elif opcion == "2":
            agenda_id = seleccionar_agenda(usuario.id)
            if agenda_id is None:
                pausar()
                continue
            categoria_id = seleccionar_categoria()
            if categoria_id is None:
                pausar()
                continue

            titulo = input("Título de la tarea: ")
            descripcion = input("Descripción (opcional): ")
            fecha = input("Fecha límite (AAAA-MM-DD): ")
            hora = input("Hora (HH:MM 24h): ")
            prioridad = (
                input(f"Prioridad ({'/'.join(PRIORIDADES)}) [MEDIA]: ").strip()
                or "MEDIA"
            )
            recurrencia = (
                input(
                    f"Recurrencia ({'/'.join(PATRONES_RECURRENCIA)}) [NINGUNO]: "
                ).strip()
                or "NINGUNO"
            )
            avance = input("Porcentaje de avance inicial (0-100) [0]: ").strip() or "0"
            try:
                t = negocio_tarea.crear_tarea(
                    usuario.id,
                    agenda_id,
                    categoria_id,
                    titulo,
                    descripcion,
                    fecha,
                    hora,
                    prioridad,
                    recurrencia,
                    avance,
                )
                mostrar_exito(f"Tarea #{t.id} '{t.actividad.titulo}' creada.")
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "3":
            tid = leer_entero("ID de la tarea a actualizar: ")
            if tid is not None:
                print("(Presione ENTER para mantener el valor actual)")
                titulo = input("Nuevo título: ")
                fecha = input("Nueva fecha (AAAA-MM-DD): ")
                hora = input("Nueva hora (HH:MM): ")
                prioridad = input(f"Nueva prioridad ({'/'.join(PRIORIDADES)}): ")
                avance = input("Nuevo porcentaje de avance (0-100): ")
                try:
                    negocio_tarea.actualizar_tarea(
                        tid,
                        usuario.id,
                        titulo=titulo,
                        fecha_str=fecha,
                        hora_str=hora,
                        prioridad=prioridad,
                        porcentaje_avance=avance,
                    )
                    mostrar_exito("Tarea actualizada correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "4":
            tid = leer_entero("ID de la tarea a completar: ")
            if tid is not None:
                try:
                    negocio_tarea.marcar_tarea_completada(tid, usuario.id)
                    mostrar_exito("Tarea marcada como completada (100%).")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "5":
            tid = leer_entero("ID de la tarea a deshabilitar: ")
            if tid is not None:
                try:
                    negocio_tarea.deshabilitar_tarea(tid, usuario.id)
                    mostrar_exito("Tarea deshabilitada.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()
