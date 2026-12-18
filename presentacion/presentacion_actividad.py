"""Interfaz de consola para gestión CRUD y planificación de Actividades."""

from __future__ import annotations

from typing import TYPE_CHECKING

from auxiliares.constantes import ESTADOS_ACTIVIDAD, PATRONES_RECURRENCIA, PRIORIDADES
from auxiliares.mensajes import (
    mostrar_error,
    mostrar_exito,
    mostrar_info,
    mostrar_titulo,
)
from negocio import negocio_actividad
from presentacion.presentacion_comun import (
    imprimir_tabla_actividades,
    leer_entero,
    pausar,
    seleccionar_agenda,
    seleccionar_categoria,
)

if TYPE_CHECKING:
    from negocio.negocio_usuario import UsuarioTipo as Usuario


def menu_actividades(usuario: Usuario) -> None:
    """Menú CRUD y operaciones de planificación sobre actividades."""
    while True:
        mostrar_titulo("Gestión de Actividades")
        print("  [1] Listar todas mis actividades")
        print("  [2] Crear actividad general")
        print("  [3] Buscar actividad por título")
        print("  [4] Actualizar actividad")
        print("  [5] Reprogramar fecha y hora")
        print("  [6] Cambiar estado (incluye recurrencia)")
        print("  [7] Eliminar (deshabilitar) actividad")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            imprimir_tabla_actividades(
                negocio_actividad.listar_actividades_usuario(usuario.id)
            )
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

            titulo = input("Título: ")
            descripcion = input("Descripción (opcional): ")
            fecha = input("Fecha (AAAA-MM-DD): ")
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
            try:
                act = negocio_actividad.crear_actividad(
                    usuario_id=usuario.id,
                    agenda_id=agenda_id,
                    categoria_id=categoria_id,
                    titulo=titulo,
                    descripcion=descripcion,
                    fecha_str=fecha,
                    hora_str=hora,
                    prioridad=prioridad,
                    patron_recurrencia=recurrencia,
                )
                mostrar_exito(f"Actividad #{act.id} '{act.titulo}' creada.")
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "3":
            texto = input("Ingrese título o parte del título: ")
            try:
                resultados = negocio_actividad.buscar_actividades_por_titulo(
                    texto, usuario.id
                )
                imprimir_tabla_actividades(resultados)
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "4":
            aid = leer_entero("ID de actividad a actualizar: ")
            if aid is not None:
                print("(Presione ENTER para mantener el valor actual)")
                titulo = input("Nuevo título: ")
                descripcion = input("Nueva descripción: ")
                fecha = input("Nueva fecha (AAAA-MM-DD): ")
                hora = input("Nueva hora (HH:MM): ")
                prioridad = input(f"Nueva prioridad ({'/'.join(PRIORIDADES)}): ")
                try:
                    negocio_actividad.actualizar_actividad(
                        actividad_id=aid,
                        usuario_id=usuario.id,
                        titulo=titulo,
                        descripcion=descripcion,
                        fecha_str=fecha,
                        hora_str=hora,
                        prioridad=prioridad,
                    )
                    mostrar_exito("Actividad actualizada correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "5":
            aid = leer_entero("ID de actividad a reprogramar: ")
            if aid is not None:
                nueva_fecha = input("Nueva fecha (AAAA-MM-DD): ")
                nueva_hora = input("Nueva hora (HH:MM): ")
                try:
                    act = negocio_actividad.reprogramar_actividad(
                        aid, usuario.id, nueva_fecha, nueva_hora
                    )
                    mostrar_exito(
                        f"Actividad #{act.id} reprogramada para {act.fecha} a las {act.hora}."
                    )
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "6":
            aid = leer_entero("ID de actividad: ")
            if aid is not None:
                estado = input(f"Nuevo estado ({'/'.join(ESTADOS_ACTIVIDAD)}): ")
                try:
                    act, siguiente = negocio_actividad.cambiar_estado_actividad(
                        aid, usuario.id, estado
                    )
                    mostrar_exito(f"Actividad #{act.id} actualizada a {act.estado}.")
                    if siguiente is not None:
                        mostrar_info(
                            f"Actividad recurrente: se programó la siguiente ocurrencia "
                            f"(#{siguiente.id}) para el {siguiente.fecha}."
                        )
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "7":
            aid = leer_entero("ID de actividad a deshabilitar: ")
            if aid is not None:
                try:
                    negocio_actividad.deshabilitar_actividad(aid, usuario.id)
                    mostrar_exito("Actividad deshabilitada correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()
