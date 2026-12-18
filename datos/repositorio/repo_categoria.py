"""Repositorio de funciones para la entidad Categoria."""

from datos.modelos.categoria import Categoria


def guardar_categoria(categoria: Categoria) -> Categoria:
    """Guarda o actualiza una categoría usando save()."""
    categoria.save()
    return categoria


def listar_categorias(solo_activas: bool = True) -> list[Categoria]:
    """Retorna las categorías ordenadas alfabéticamente."""
    query = Categoria.select().order_by(Categoria.id)
    if solo_activas:
        query = query.where(Categoria.activa == True)
    return list(query)


def buscar_categoria_por_id(categoria_id: int) -> Categoria | None:
    """Busca una categoría por su ID."""
    return Categoria.get_or_none(Categoria.id == categoria_id)


def buscar_categoria_por_nombre(nombre: str) -> Categoria | None:
    """Busca una categoría por nombre exacto (insensible a mayúsculas)."""
    return Categoria.get_or_none(
        Categoria.nombre ** nombre.strip()
    )


def deshabilitar_categoria(categoria: Categoria) -> Categoria:
    """Deshabilita lógicamente una categoría."""
    categoria.activa = False
    categoria.save()
    return categoria
