"""Interfaz de consola para gestión CRUD de Eventos."""

from __future__ import annotations

from typing import TYPE_CHECKING

from auxiliares.constantes import PATRONES_RECURRENCIA, PRIORIDADES
from auxiliares.mensajes import mostrar_error, mostrar_exito, mostrar_titulo
from negocio import negocio_evento
from presentacion.presentacion_comun import (
    imprimir_tabla,
    leer_entero,
    pausar,
    seleccionar_agenda,
    seleccionar_categoria,
)

if TYPE_CHECKING:
    from negocio.negocio_usuario import UsuarioTipo as Usuario


def _imprimir_eventos(eventos: list) -> None:
    imprimir_tabla(
        ["ID", "Título", "Fecha", "Hora", "Ubicación", "Asistentes", "Confirmada", "Estado"],
        [
            [
                e.id,
                e.actividad.titulo,
                str(e.actividad.fecha),
                e.actividad.hora,
                e.ubicacion,
                e.asistentes,
                "Sí" if e.asistencia_confirmada else "No",
                e.actividad.estado,
            ]
            for e in eventos
        ],
    )


def menu_eventos(usuario: Usuario) -> None:
    """Menú CRUD de eventos."""
    while True:
        mostrar_titulo("Gestión de Eventos")
        print("  [1] Listar eventos")
        print("  [2] Crear evento")
        print("  [3] Buscar eventos por ubicación")
        print("  [4] Actualizar evento")
        print("  [5] Confirmar asistencia")
        print("  [6] Eliminar (deshabilitar) evento")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            _imprimir_eventos(negocio_evento.listar_eventos_usuario(usuario.id))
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

            titulo = input("Título del evento: ")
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
            ubicacion = input("Ubicación: ")
            asistentes = input("Asistentes (opcional): ")
            try:
                ev = negocio_evento.crear_evento(
                    usuario.id,
                    agenda_id,
                    categoria_id,
                    titulo,
                    descripcion,
                    fecha,
                    hora,
                    prioridad,
                    recurrencia,
                    ubicacion,
                    asistentes,
                )
                mostrar_exito(f"Evento #{ev.id} '{ev.actividad.titulo}' creado.")
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "3":
            ubicacion = input("Ubicación a buscar: ")
            try:
                _imprimir_eventos(
                    negocio_evento.buscar_eventos_por_ubicacion(ubicacion, usuario.id)
                )
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "4":
            eid = leer_entero("ID del evento a actualizar: ")
            if eid is not None:
                print("(Presione ENTER para mantener el valor actual)")
                titulo = input("Nuevo título: ")
                fecha = input("Nueva fecha (AAAA-MM-DD): ")
                hora = input("Nueva hora (HH:MM): ")
                prioridad = input(f"Nueva prioridad ({'/'.join(PRIORIDADES)}): ")
                ubicacion = input("Nueva ubicación: ")
                asistentes = input("Nuevos asistentes: ")
                try:
                    negocio_evento.actualizar_evento(
                        eid,
                        usuario.id,
                        titulo=titulo,
                        fecha_str=fecha,
                        hora_str=hora,
                        prioridad=prioridad,
                        ubicacion=ubicacion,
                        asistentes=asistentes,
                    )
                    mostrar_exito("Evento actualizado correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "5":
            eid = leer_entero("ID del evento para confirmar asistencia: ")
            if eid is not None:
                asistentes = input("Actualizar asistentes (opcional, Enter para omitir): ")
                try:
                    negocio_evento.confirmar_asistencia_evento(eid, usuario.id, asistentes)
                    mostrar_exito("Asistencia confirmada.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "6":
            eid = leer_entero("ID del evento a deshabilitar: ")
            if eid is not None:
                try:
                    negocio_evento.deshabilitar_evento(eid, usuario.id)
                    mostrar_exito("Evento deshabilitado.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()
