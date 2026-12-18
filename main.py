"""Punto de entrada principal de la aplicación Agenda Personal Inteligente."""

from auxiliares.mensajes import mostrar_error, mostrar_info
from datos.conexion import cerrar_conexion, inicializar_tablas
from datos.modelos import TODOS_LOS_MODELOS
from negocio.negocio_categoria import asegurar_categorias_iniciales
from negocio.negocio_usuario import asegurar_usuario_admin_inicial
from presentacion.menu import ejecutar_menu_principal
from presentacion.presentacion_login import ejecutar_login


def main() -> None:
    """Inicializa la base de datos, autentica al usuario y lanza el menú principal."""
    try:
        inicializar_tablas(TODOS_LOS_MODELOS)
        asegurar_categorias_iniciales()
        asegurar_usuario_admin_inicial()

        while True:
            usuario = ejecutar_login()
            if usuario is None:
                mostrar_info("Gracias por utilizar Agenda Personal Inteligente. ¡Hasta pronto!")
                break
            ejecutar_menu_principal(usuario)
    except KeyboardInterrupt:
        print("\nEjecución interrumpida por el usuario.")
    except Exception as exc:
        mostrar_error(f"Error crítico de ejecución o conexión a BD: {exc}")
    finally:
        cerrar_conexion()


if __name__ == "__main__":
    main()
