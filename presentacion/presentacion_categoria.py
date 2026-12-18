"""Interfaz de consola para gestión CRUD de Categorías."""

from auxiliares.mensajes import mostrar_error, mostrar_exito, mostrar_titulo
from negocio import negocio_categoria
from presentacion.presentacion_comun import imprimir_tabla, leer_entero, pausar


def menu_categorias() -> None:
    """Menú CRUD de categorías."""
    while True:
        mostrar_titulo("Gestión de Categorías")
        print("  [1] Listar categorías")
        print("  [2] Crear categoría")
        print("  [3] Actualizar categoría")
        print("  [4] Deshabilitar categoría")
        print("  [0] Volver")

        opcion = input("\nSeleccione una opción: ").strip()
        if opcion == "1":
            cats = negocio_categoria.listar_categorias()
            imprimir_tabla(
                ["ID", "Nombre", "Descripción"],
                [[c.id, c.nombre, c.descripcion] for c in cats],
            )
            pausar()
        elif opcion == "2":
            nombre = input("Nombre de la categoría: ")
            descripcion = input("Descripción (opcional): ")
            try:
                cat = negocio_categoria.crear_categoria(nombre, descripcion)
                mostrar_exito(f"Categoría '{cat.nombre}' (#{cat.id}) creada.")
            except ValueError as exc:
                mostrar_error(str(exc))
            pausar()
        elif opcion == "3":
            cid = leer_entero("ID de categoría a actualizar: ")
            if cid is not None:
                nombre = input("Nuevo nombre (Enter para mantener): ")
                descripcion = input("Nueva descripción (Enter para mantener): ")
                try:
                    negocio_categoria.actualizar_categoria(cid, nombre, descripcion)
                    mostrar_exito("Categoría actualizada correctamente.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "4":
            cid = leer_entero("ID de categoría a deshabilitar: ")
            if cid is not None:
                try:
                    negocio_categoria.deshabilitar_categoria(cid)
                    mostrar_exito("Categoría deshabilitada.")
                except ValueError as exc:
                    mostrar_error(str(exc))
            pausar()
        elif opcion == "0":
            break
        else:
            mostrar_error("Opción inválida.")
            pausar()
