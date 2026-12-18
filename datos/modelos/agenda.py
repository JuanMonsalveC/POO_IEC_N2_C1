"""Modelo ORM para la entidad Agenda."""

from peewee import AutoField, BooleanField, CharField, ForeignKeyField
from datos.model_base import ModelBase
from datos.modelos.usuario import Usuario


class Agenda(ModelBase):
    """Representa una agenda personal perteneciente a un usuario."""

    id = AutoField()
    nombre = CharField(max_length=80)
    descripcion = CharField(max_length=200, default="")
    usuario = ForeignKeyField(Usuario, backref="agendas", on_delete="CASCADE")
    activa = BooleanField(default=True)

    class Meta:
        table_name = "agenda"

    def contar_actividades(self) -> int:
        """Retorna la cantidad de actividades activas asociadas a la agenda."""
        return self.actividades.where(self.actividades.model.activa == True).count()

    def obtener_resumen(self) -> str:
        return f"Agenda #{self.id}: {self.nombre} (Propietario: {self.usuario.nombre})"
