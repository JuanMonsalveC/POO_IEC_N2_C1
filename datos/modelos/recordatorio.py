"""Modelo ORM para la entidad Recordatorio."""

from datetime import datetime, timedelta
from peewee import AutoField, BooleanField, CharField, DateTimeField, ForeignKeyField
from datos.model_base import ModelBase
from datos.modelos.actividad import Actividad


class Recordatorio(ModelBase):
    """Alerta programada asociada a una actividad."""

    id = AutoField()
    actividad = ForeignKeyField(Actividad, backref="recordatorios", on_delete="CASCADE")
    fecha_hora_alerta = DateTimeField()
    mensaje = CharField(max_length=200)
    enviado = BooleanField(default=False)
    activo = BooleanField(default=True)

    class Meta:
        table_name = "recordatorio"

    def esta_proximo(self, horas: int = 24, referencia: datetime | None = None) -> bool:
        """Indica si la alerta está pendiente y dentro de las próximas horas."""
        ahora = referencia or datetime.now()
        limite = ahora + timedelta(hours=horas)
        return (
            self.activo
            and not self.enviado
            and ahora <= self.fecha_hora_alerta <= limite
        )

    def marcar_enviado(self) -> None:
        """Marca el recordatorio como notificado."""
        self.enviado = True

    def obtener_resumen(self) -> str:
        estado = "Enviado" if self.enviado else "Pendiente"
        return (
            f"Recordatorio #{self.id} ({self.actividad.titulo}) | "
            f"{self.fecha_hora_alerta:%Y-%m-%d %H:%M} | {estado}"
        )
