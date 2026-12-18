"""Validaciones estrictas de entrada para datos del sistema."""

import re
from datetime import date, datetime


_REGEX_NOMBRE_PERSONA = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+(?: [A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)*$")
_REGEX_USERNAME = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{2,29}$")
_REGEX_CORREO = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_REGEX_TITULO = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ .,;:()\-_/!¡?¿#]+$")


def validar_texto_no_vacio(
    texto: str, campo: str, min_len: int = 2, max_len: int = 120
) -> str:
    """Valida que un texto no esté vacío y cumpla con longitud y caracteres permitidos."""
    if not isinstance(texto, str):
        raise ValueError(f"El campo '{campo}' debe ser texto.")
    limpio = " ".join(texto.strip().split())
    if len(limpio) < min_len:
        raise ValueError(
            f"El campo '{campo}' debe tener al menos {min_len} caracteres."
        )
    if len(limpio) > max_len:
        raise ValueError(
            f"El campo '{campo}' no puede superar los {max_len} caracteres."
        )
    if not _REGEX_TITULO.match(limpio):
        raise ValueError(
            f"El campo '{campo}' contiene caracteres no permitidos."
        )
    return limpio


def validar_nombre_persona(nombre: str, campo: str = "nombre") -> str:
    """Valida que el nombre contenga solo letras y espacios simples."""
    if not isinstance(nombre, str):
        raise ValueError(f"El campo '{campo}' debe ser texto.")
    limpio = " ".join(nombre.strip().split())
    if len(limpio) < 2 or len(limpio) > 80:
        raise ValueError(
            f"El '{campo}' debe tener entre 2 y 80 caracteres."
        )
    if not _REGEX_NOMBRE_PERSONA.match(limpio):
        raise ValueError(
            f"El '{campo}' solo puede contener letras y espacios (sin números ni símbolos)."
        )
    return limpio


def validar_username(username: str) -> str:
    """Valida formato de nombre de usuario (3-30 caracteres, inicia con letra)."""
    if not isinstance(username, str):
        raise ValueError("El nombre de usuario debe ser texto.")
    limpio = username.strip()
    if not _REGEX_USERNAME.match(limpio):
        raise ValueError(
            "El usuario debe iniciar con una letra, tener entre 3 y 30 caracteres "
            "y solo usar letras, números, '.', '_' o '-' (sin espacios)."
        )
    return limpio.lower()


def validar_correo(correo: str) -> str:
    """Valida la estructura de un correo electrónico."""
    if not isinstance(correo, str):
        raise ValueError("El correo debe ser texto.")
    limpio = correo.strip().lower()
    if len(limpio) > 120 or ".." in limpio or not _REGEX_CORREO.match(limpio):
        raise ValueError(
            "Formato de correo inválido. Ejemplo válido: usuario@dominio.com"
        )
    return limpio


def validar_password(password: str) -> str:
    """Valida fortaleza mínima de contraseña (mínimo 6 caracteres, letra y número, sin espacios)."""
    if not isinstance(password, str) or not password:
        raise ValueError("La contraseña no puede estar vacía.")
    if " " in password:
        raise ValueError("La contraseña no debe contener espacios.")
    if len(password) < 6:
        raise ValueError("La contraseña debe tener al menos 6 caracteres.")
    if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
        raise ValueError(
            "La contraseña debe incluir al menos una letra y un número."
        )
    return password


def validar_fecha(fecha_str: str, campo: str = "fecha") -> date:
    """Valida formato YYYY-MM-DD y verifica que sea una fecha calendario real."""
    if not isinstance(fecha_str, str):
        raise ValueError(f"La {campo} debe ingresarse como texto (AAAA-MM-DD).")
    limpio = fecha_str.strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", limpio):
        raise ValueError(
            f"Formato de {campo} inválido. Use exactamente AAAA-MM-DD (ej. 2026-12-20)."
        )
    try:
        return datetime.strptime(limpio, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"La {campo} '{limpio}' no existe en el calendario.") from exc


def validar_hora(hora_str: str, campo: str = "hora") -> str:
    """Valida formato HH:MM en reloj de 24 horas (00:00 a 23:59)."""
    if not isinstance(hora_str, str):
        raise ValueError(f"La {campo} debe ingresarse como texto (HH:MM).")
    limpio = hora_str.strip()
    if not re.match(r"^\d{2}:\d{2}$", limpio):
        raise ValueError(
            f"Formato de {campo} inválido. Use exactamente HH:MM en 24h (ej. 09:30 o 18:45)."
        )
    try:
        dt = datetime.strptime(limpio, "%H:%M")
        return dt.strftime("%H:%M")
    except ValueError as exc:
        raise ValueError(f"La {campo} '{limpio}' no es una hora válida (00:00 - 23:59).") from exc


def validar_fecha_hora(fecha_hora_str: str, campo: str = "fecha y hora") -> datetime:
    """Valida formato AAAA-MM-DD HH:MM y devuelve un objeto datetime."""
    if not isinstance(fecha_hora_str, str):
        raise ValueError(f"La {campo} debe ser texto (AAAA-MM-DD HH:MM).")
    limpio = " ".join(fecha_hora_str.strip().split())
    if not re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$", limpio):
        raise ValueError(
            f"Formato de {campo} inválido. Use AAAA-MM-DD HH:MM (ej. 2026-12-20 14:30)."
        )
    try:
        return datetime.strptime(limpio, "%Y-%m-%d %H:%M")
    except ValueError as exc:
        raise ValueError(f"La {campo} '{limpio}' no es válida.") from exc


def validar_entero(
    valor_str: str,
    campo: str,
    minimo: int | None = None,
    maximo: int | None = None,
) -> int:
    """Valida que el valor represente un número entero dentro del rango permitido."""
    limpio = str(valor_str).strip()
    if not re.match(r"^-?\d+$", limpio):
        raise ValueError(f"El campo '{campo}' debe ser un número entero válido.")
    numero = int(limpio)
    if minimo is not None and numero < minimo:
        raise ValueError(f"El campo '{campo}' debe ser mayor o igual a {minimo}.")
    if maximo is not None and numero > maximo:
        raise ValueError(f"El campo '{campo}' debe ser menor o igual a {maximo}.")
    return numero


def validar_porcentaje(valor_str: str) -> int:
    """Valida un porcentaje entero entre 0 y 100."""
    return validar_entero(valor_str, "porcentaje de avance", minimo=0, maximo=100)


def validar_opcion_lista(valor: str, opciones: tuple[str, ...], campo: str) -> str:
    """Valida que el valor pertenezca a una lista de opciones permitidas."""
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(
            f"Debe seleccionar un valor válido para '{campo}': {', '.join(opciones)}."
        )
    normalizado = valor.strip().upper()
    if normalizado not in opciones:
        raise ValueError(
            f"'{valor}' no es válido para '{campo}'. Opciones: {', '.join(opciones)}."
        )
    return normalizado


def validar_confirmacion(valor_str: str) -> bool:
    """Valida respuesta s/n o si/no y retorna booleano."""
    limpio = str(valor_str).strip().lower()
    if limpio in ("s", "si", "sí"):
        return True
    if limpio in ("n", "no"):
        return False
    raise ValueError("Respuesta inválida. Ingrese 's' (sí) o 'n' (no).")
