"""Modelo ORM para la entidad Actividad."""

from datetime import date, timedelta
from peewee import AutoField, BooleanField, CharField, DateField, ForeignKeyField
from datos.model_base import ModelBase
from datos.modelos.agenda import Agenda
from datos.modelos.categoria import Categoria


class Actividad(ModelBase):
    """Entidad base de planificación y seguimiento de actividades."""

    id = AutoField()
    titulo = CharField(max_length=120)
    descripcion = CharField(max_length=255, default="")
    fecha = DateField()
    hora = CharField(max_length=5)
    prioridad = CharField(max_length=20, default="MEDIA")
    estado = CharField(max_length=20, default="PENDIENTE")
    tipo = CharField(max_length=20, default="GENERAL")
    patron_recurrencia = CharField(max_length=20, default="NINGUNO")
    agenda = ForeignKeyField(Agenda, backref="actividades", on_delete="CASCADE")
    categoria = ForeignKeyField(Categoria, backref="actividades", on_delete="RESTRICT")
    activa = BooleanField(default=True)

    class Meta:
        table_name = "actividad"

    def reprogramar(self, nueva_fecha: date, nueva_hora: str) -> None:
        """Actualiza la fecha y hora de la actividad."""
        self.fecha = nueva_fecha
        self.hora = nueva_hora

    def cambiar_estado(self, nuevo_estado: str) -> None:
        """Actualiza el estado de seguimiento de la actividad."""
        self.estado = nuevo_estado

    def es_vencida(self, referencia: date | None = None) -> bool:
        """Indica si la actividad está vencida respecto a una fecha de referencia."""
        hoy = referencia or date.today()
        return (
            self.activa
            and self.estado in ("PENDIENTE", "EN_PROGRESO")
            and self.fecha < hoy
        )

    def es_proxima(self, dias: int = 7, referencia: date | None = None) -> bool:
        """Indica si la actividad ocurre dentro de los próximos días."""
        hoy = referencia or date.today()
        limite = hoy + timedelta(days=dias)
        return (
            self.activa
            and self.estado in ("PENDIENTE", "EN_PROGRESO")
            and hoy <= self.fecha <= limite
        )

    def generar_siguiente_ocurrencia(self) -> date | None:
        """Calcula la siguiente fecha según el patrón de recurrencia."""
        if self.patron_recurrencia == "DIARIO":
            return self.fecha + timedelta(days=1)
        if self.patron_recurrencia == "SEMANAL":
            return self.fecha + timedelta(weeks=1)
        if self.patron_recurrencia == "MENSUAL":
            mes = self.fecha.month + 1
            anio = self.fecha.year + (mes - 1) // 12
            mes = ((mes - 1) % 12) + 1
            dia = min(self.fecha.day, 28)
            return date(anio, mes, dia)
        if self.patron_recurrencia == "ANUAL":
            try:
                return date(self.fecha.year + 1, self.fecha.month, self.fecha.day)
            except ValueError:
                return date(self.fecha.year + 1, self.fecha.month, 28)
        return None

    def obtener_resumen(self) -> str:
        return (
            f"[{self.tipo}] #{self.id} {self.titulo} | "
            f"{self.fecha} {self.hora} | {self.prioridad} | {self.estado}"
        )
