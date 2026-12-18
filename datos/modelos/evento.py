"""Modelo ORM para la entidad Evento (especialización de Actividad)."""

from peewee import AutoField, BooleanField, CharField, ForeignKeyField
from datos.model_base import ModelBase
from datos.modelos.actividad import Actividad


class Evento(ModelBase):
    """Representa un evento con ubicación y control de asistentes."""

    id = AutoField()
    actividad = ForeignKeyField(
        Actividad, backref="evento_detalle", unique=True, on_delete="CASCADE"
    )
    ubicacion = CharField(max_length=150)
    asistentes = CharField(max_length=255, default="")
    asistencia_confirmada = BooleanField(default=False)

    class Meta:
        table_name = "evento"

    def confirmar_asistencia(self, asistentes_actualizados: str | None = None) -> None:
        """Marca la asistencia del evento como confirmada y actualiza asistentes si se indica."""
        if asistentes_actualizados is not None:
            self.asistentes = asistentes_actualizados
        self.asistencia_confirmada = True

    def obtener_resumen(self) -> str:
        conf = "Confirmada" if self.asistencia_confirmada else "Pendiente"
        return (
            f"[EVENTO] #{self.id} {self.actividad.titulo} | "
            f"Lugar: {self.ubicacion} | Asistencia: {conf}"
        )
