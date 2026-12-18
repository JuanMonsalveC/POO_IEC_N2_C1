"""Utilidades compartidas para la capa de presentación en consola."""

from prettytable import PrettyTable
from auxiliares.mensajes import mostrar_advertencia, mostrar_error
from auxiliares.validaciones import validar_entero
from negocio import negocio_agenda, negocio_categoria


def pausar() -> None:
    """Espera confirmación del usuario antes de continuar."""
    input("\nPresione ENTER para continuar...")


def leer_entero(mensaje: str, minimo: int | None = 1) -> int | None:
    """Solicita un número entero y retorna None si el ingreso es inválido."""
    valor = input(mensaje).strip()
    try:
        return validar_entero(valor, "opción/ID", minimo=minimo)
    except ValueError as exc:
        mostrar_error(str(exc))
        return None


def imprimir_tabla(columnas: list[str], filas: list[list]) -> None:
    """Imprime una tabla formateada con PrettyTable."""
    if not filas:
        mostrar_advertencia("No hay registros para mostrar.")
        return
    tabla = PrettyTable()
    tabla.field_names = columnas
    tabla.align = "l"
    for fila in filas:
        tabla.add_row(fila)
    print(tabla)


def imprimir_tabla_actividades(actividades: list) -> None:
    """Muestra una lista de actividades en formato tabular."""
    filas = [
        [
            act.id,
            act.tipo,
            act.titulo,
            str(act.fecha),
            act.hora,
            act.prioridad,
            act.estado,
            act.patron_recurrencia,
            act.categoria.nombre,
            act.agenda.nombre,
        ]
        for act in actividades
    ]
    imprimir_tabla(
        [
            "ID",
            "Tipo",
            "Título",
            "Fecha",
            "Hora",
            "Prioridad",
            "Estado",
            "Recurrencia",
            "Categoría",
            "Agenda",
        ],
        filas,
    )


def seleccionar_agenda(usuario_id: int) -> int | None:
    """Muestra las agendas del usuario y solicita el ID a utilizar."""
    agendas = negocio_agenda.listar_agendas_usuario(usuario_id)
    if not agendas:
        mostrar_advertencia("No tienes agendas activas. Crea una primero.")
        return None
    imprimir_tabla(
        ["ID", "Nombre", "Descripción"],
        [[a.id, a.nombre, a.descripcion] for a in agendas],
    )
    return leer_entero("Seleccione ID de Agenda: ")


def seleccionar_categoria() -> int | None:
    """Muestra las categorías activas y solicita el ID a utilizar."""
    categorias = negocio_categoria.listar_categorias()
    if not categorias:
        mostrar_advertencia("No hay categorías disponibles. Crea una primero.")
        return None
    imprimir_tabla(
        ["ID", "Nombre", "Descripción"],
        [[c.id, c.nombre, c.descripcion] for c in categorias],
    )
    return leer_entero("Seleccione ID de Categoría: ")
