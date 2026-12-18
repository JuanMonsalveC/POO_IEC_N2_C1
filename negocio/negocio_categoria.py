"""Lógica de negocio para la gestión de categorías de actividades."""

from auxiliares.validaciones import validar_texto_no_vacio
from datos.modelos.categoria import Categoria
from datos.repositorio import repo_categoria


def asegurar_categorias_iniciales() -> None:
    """Crea categorías base si la tabla está vacía."""
    if repo_categoria.listar_categorias(solo_activas=False):
        return
    iniciales = (
        ("Personal", "Actividades personales y compromisos cotidianos"),
        ("Trabajo", "Reuniones, entregas y tareas laborales"),
        ("Estudios", "Clases, evaluaciones y proyectos académicos"),
        ("Salud", "Controles médicos, deporte y bienestar"),
        ("Hogar", "Trámites, compras y mantenimiento del hogar"),
    )
    for nombre, desc in iniciales:
        repo_categoria.guardar_categoria(
            Categoria(nombre=nombre, descripcion=desc, activa=True)
        )


def crear_categoria(nombre: str, descripcion: str = "") -> Categoria:
    """Valida y registra una nueva categoría."""
    nombre_ok = validar_texto_no_vacio(nombre, "nombre de categoría", min_len=2, max_len=60)
    desc_ok = (
        validar_texto_no_vacio(descripcion, "descripción", min_len=2, max_len=200)
        if descripcion.strip()
        else ""
    )
    existente = repo_categoria.buscar_categoria_por_nombre(nombre_ok)
    if existente is not None:
        if existente.activa:
            raise ValueError(f"La categoría '{nombre_ok}' ya existe.")
        existente.activa = True
        existente.descripcion = desc_ok
        return repo_categoria.guardar_categoria(existente)

    categoria = Categoria(nombre=nombre_ok, descripcion=desc_ok, activa=True)
    return repo_categoria.guardar_categoria(categoria)


def listar_categorias() -> list[Categoria]:
    """Lista todas las categorías activas."""
    return repo_categoria.listar_categorias(solo_activas=True)


def buscar_categoria(categoria_id: int) -> Categoria:
    """Busca una categoría activa por ID."""
    categoria = repo_categoria.buscar_categoria_por_id(categoria_id)
    if categoria is None or not categoria.activa:
        raise ValueError(f"No existe una categoría activa con ID {categoria_id}.")
    return categoria


def actualizar_categoria(
    categoria_id: int, nombre: str | None = None, descripcion: str | None = None
) -> Categoria:
    """Actualiza el nombre o descripción de una categoría."""
    categoria = buscar_categoria(categoria_id)
    if nombre is not None and nombre.strip():
        nombre_ok = validar_texto_no_vacio(nombre, "nombre de categoría", min_len=2, max_len=60)
        existente = repo_categoria.buscar_categoria_por_nombre(nombre_ok)
        if existente is not None and existente.id != categoria.id:
            raise ValueError(f"Ya existe otra categoría llamada '{nombre_ok}'.")
        categoria.nombre = nombre_ok
    if descripcion is not None and descripcion.strip():
        categoria.descripcion = validar_texto_no_vacio(
            descripcion, "descripción", min_len=2, max_len=200
        )
    return repo_categoria.guardar_categoria(categoria)


def deshabilitar_categoria(categoria_id: int) -> Categoria:
    """Deshabilita lógicamente una categoría si no tiene actividades activas."""
    categoria = buscar_categoria(categoria_id)
    activas = categoria.actividades.where(categoria.actividades.model.activa == True).count()
    if activas > 0:
        raise ValueError(
            "No se puede deshabilitar una categoría que tiene actividades activas asociadas."
        )
    return repo_categoria.deshabilitar_categoria(categoria)
