"""Modelo ORM para la entidad Tarea (especialización de Actividad)."""

from peewee import AutoField, BooleanField, ForeignKeyField, IntegerField
from datos.model_base import ModelBase
from datos.modelos.actividad import Actividad


class Tarea(ModelBase):
    """Representa una tarea con porcentaje de avance y estado de completitud."""

    id = AutoField()
    actividad = ForeignKeyField(
        Actividad, backref="tarea_detalle", unique=True, on_delete="CASCADE"
    )
    porcentaje_avance = IntegerField(default=0)
    completada = BooleanField(default=False)

    class Meta:
        table_name = "tarea"

    @property
    def esta_completada(self) -> bool:
        """Propiedad de solo lectura que refleja el estado de completitud."""
        return bool(self.completada) and self.porcentaje_avance == 100

    def actualizar_avance(self, porcentaje: int) -> None:
        """Actualiza el porcentaje de avance (0-100) y sincroniza completitud.

        Encapsula la invariante de negocio: el avance nunca sale del rango [0, 100]
        y `completada` solo es True cuando el avance alcanza 100%.
        """
        self.porcentaje_avance = max(0, min(100, int(porcentaje)))
        self.completada = self.porcentaje_avance == 100

    def marcar_completada(self) -> None:
        """Marca la tarea al 100% como completada."""
        self.porcentaje_avance = 100
        self.completada = True

    def obtener_resumen(self) -> str:
        estado = "Completada" if self.completada else f"{self.porcentaje_avance}%"
        return f"[TAREA] #{self.id} {self.actividad.titulo} | Avance: {estado}"
