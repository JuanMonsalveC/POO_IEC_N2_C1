"""Mensajes reutilizables para la interfaz de consola."""


def mostrar_titulo(titulo: str) -> None:
    """Imprime un encabezado formateado en consola."""
    linea = "=" * 60
    print(f"\n{linea}")
    print(f"  {titulo.upper()}")
    print(f"{linea}")


def mostrar_subtitulo(subtitulo: str) -> None:
    """Imprime un subtítulo formateado en consola."""
    print(f"\n--- {subtitulo} ---")


def mostrar_exito(mensaje: str) -> None:
    """Muestra un mensaje de operación exitosa."""
    print(f"[OK] {mensaje}")


def mostrar_error(mensaje: str) -> None:
    """Muestra un mensaje de error."""
    print(f"[ERROR] {mensaje}")


def mostrar_advertencia(mensaje: str) -> None:
    """Muestra un mensaje de advertencia."""
    print(f"[AVISO] {mensaje}")


def mostrar_info(mensaje: str) -> None:
    """Muestra un mensaje informativo."""
    print(f"[INFO] {mensaje}")
