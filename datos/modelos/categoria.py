"""Modelo ORM para la entidad Categoria."""

from peewee import AutoField, BooleanField, CharField
from datos.model_base import ModelBase


class Categoria(ModelBase):
    """Clasificación temática para actividades (Trabajo, Salud, Estudios, etc.)."""

    id = AutoField()
    nombre = CharField(max_length=60, unique=True)
    descripcion = CharField(max_length=200, default="")
    activa = BooleanField(default=True)

    class Meta:
        table_name = "categoria"

    def obtener_resumen(self) -> str:
        return f"Categoría #{self.id}: {self.nombre}"
