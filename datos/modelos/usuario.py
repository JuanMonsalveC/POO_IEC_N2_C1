"""Modelo ORM para la entidad Usuario."""

from datetime import datetime
from peewee import AutoField, BooleanField, CharField, DateTimeField
from datos.model_base import ModelBase


class Usuario(ModelBase):
    """Representa a un usuario autenticado del sistema."""

    id = AutoField()
    nombre = CharField(max_length=80)
    username = CharField(max_length=30, unique=True)
    correo = CharField(max_length=120, unique=True)
    password_hash = CharField(max_length=255)
    rol = CharField(max_length=20, default="USUARIO")
    activo = BooleanField(default=True)
    creado_en = DateTimeField(default=datetime.now)

    class Meta:
        table_name = "usuario"

    @property
    def es_admin(self) -> bool:
        """Indica si el usuario posee privilegios de administrador."""
        return self.rol == "ADMIN"

    def esta_activo(self) -> bool:
        """Indica si el usuario se encuentra habilitado."""
        return bool(self.activo)

    def obtener_resumen(self) -> str:
        """Retorna un resumen legible sin exponer el hash de contraseña."""
        estado = "Activo" if self.activo else "Deshabilitado"
        return f"Usuario #{self.id}: {self.nombre} (@{self.username}) [{self.rol} - {estado}]"
