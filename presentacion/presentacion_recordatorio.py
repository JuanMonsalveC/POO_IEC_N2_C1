"""Interfaz de consola para gestión CRUD de Recordatorios."""

from __future__ import annotations

from typing import TYPE_CHECKING

from auxiliares.constantes import HORAS_ALERTA_PROXIMA_DEFECTO
from auxiliares.mensajes import mostrar_error, mostrar_exito, mostrar_titulo
from negocio import negocio_actividad, negocio_recordatorio
from presentacion.presentacion_comun import (
    imprimir_tabla,
    imprimir_tabla_actividades,
    leer_entero,
    pausar,
)

if TYPE_CHECKING:
    from negocio.negocio_usuario import UsuarioTipo as Usuario


def _imprimir_recordatorios(recordatorios: list) -> None:
    imprimir_tabla(
        ["ID", "Actividad", "Fecha/Hora Alerta", "Mensaje", "Enviado"],
        [
            [
                r.id,
                r.actividad.titulo,
                r.fecha_hora_alerta.strftime("%Y-%m-%d %H:%M"),
                r.mensaje,
                "Sí" if r.enviado else "No",
            ]
            for r in recordatorios
        ],
    )


def menu_recordatorios(usuario: Usuario) -> None:
    """Menú CRUD de recordatorios."""
    while True:
        mostrar_titulo("Gestión de Recordatorios")
        print("  [1] Listar mis recordatorios")
        print(f"  [2] Ver alertas próximas ({HORAS_ALERTA_PROXIMA_DEFECTO}h)")
        print("  [3] Crear recordatorio")
        print("  [4] Actualizar recordatorio")
        print("  [5] Marcar recordatorio como enviado")
        print("  [6] Eliminar (deshabilitar) recordatorio")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            _imprimir_recordatorios(
                negocio_recordatorio.listar_recordatorios_usuario(usuario.id)
            )
            pausar()
        elif opcion == "2":
            _imprimir_recordatorios(
                negocio_recordatorio.obtener_alertas_proximas(usuario.id)
            )
            pausar()
        elif opcion == "3":
            actividades = negocio_actividad.listar_actividades_usuario(usuario.id)
            if not actividades:
                mostrar_error("Primero debes crear al menos una actividad.")
                pausar()
                continue
            imprimir_tabla_actividades(actividades)
            aid = leer_entero("ID de la actividad a recordar: ")
            if aid is not None:
                fecha_hora = input("Fecha y hora de alerta (AAAA-MM-DD HH:MM): ")
                mensaje = input("Mensaje del recordatorio: ")
                try:
                    r = negocio_recordatorio.crear_recordatorio(
                        usuario.id, aid, fecha_hora, mensaje
                    )
                    mostrar_exito(f"Recordatorio #{r.id} programado.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "4":
            rid = leer_entero("ID del recordatorio a actualizar: ")
            if rid is not None:
                fecha_hora = input(
                    "Nueva fecha y hora (AAAA-MM-DD HH:MM, Enter para mantener): "
                )
                mensaje = input("Nuevo mensaje (Enter para mantener): ")
                try:
                    negocio_recordatorio.actualizar_recordatorio(
                        rid, usuario.id, fecha_hora, mensaje
                    )
                    mostrar_exito("Recordatorio actualizado.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "5":
            rid = leer_entero("ID del recordatorio a marcar como enviado: ")
            if rid is not None:
                try:
                    negocio_recordatorio.marcar_recordatorio_enviado(rid, usuario.id)
                    mostrar_exito("Recordatorio marcado como enviado.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "6":
            rid = leer_entero("ID del recordatorio a deshabilitar: ")
            if rid is not None:
                try:
                    negocio_recordatorio.deshabilitar_recordatorio(rid, usuario.id)
                    mostrar_exito("Recordatorio deshabilitado.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()
