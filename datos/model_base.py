"""Clase base compartida por todos los modelos ORM Peewee."""

from peewee import Model
from datos.conexion import db


class ModelBase(Model):
    """Modelo base que centraliza la configuración de base de datos y comportamiento común."""

    class Meta:
        database = db
        table_settings = ["ENGINE=InnoDB", "DEFAULT CHARSET=utf8mb4"]

    def obtener_resumen(self) -> str:
        """Retorna una representación resumida del registro (polimorfismo)."""
        return f"{self.__class__.__name__}(id={self.id})"
