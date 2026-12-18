# Diagrama de Clases UML - Agenda Personal Inteligente

```mermaid
classDiagram
    class ModelBase {
        <<abstract>>
        +obtener_resumen() str
    }

    class Usuario {
        -int id
        -str nombre
        -str username
        -str correo
        -str password_hash
        -str rol
        -bool activo
        +obtener_resumen() str
        +verificar_password(password: str) bool
        +esta_activo() bool
    }

    class Agenda {
        -int id
        -str nombre
        -str descripcion
        -Usuario usuario
        -bool activa
        +obtener_resumen() str
        +contar_actividades() int
    }

    class Categoria {
        -int id
        -str nombre
        -str descripcion
        -bool activa
        +obtener_resumen() str
    }

    class Actividad {
        -int id
        -str titulo
        -str descripcion
        -date fecha
        -str hora
        -str prioridad
        -str estado
        -str tipo
        -str patron_recurrencia
        -Agenda agenda
        -Categoria categoria
        -bool activa
        +obtener_resumen() str
        +reprogramar(nueva_fecha: date, nueva_hora: str) bool
        +cambiar_estado(nuevo_estado: str) bool
        +es_vencida() bool
        +es_proxima(dias: int) bool
        +generar_siguiente_ocurrencia() date
    }

    class Evento {
        -int id
        -Actividad actividad
        -str ubicacion
        -str asistentes
        -bool asistencia_confirmada
        +obtener_resumen() str
        +confirmar_asistencia(asistente: str) bool
    }

    class Tarea {
        -int id
        -Actividad actividad
        -int porcentaje_avance
        -bool completada
        +obtener_resumen() str
        +actualizar_avance(porcentaje: int) bool
        +marcar_completada() bool
    }

    class Recordatorio {
        -int id
        -Actividad actividad
        -datetime fecha_hora_alerta
        -str mensaje
        -bool enviado
        -bool activo
        +obtener_resumen() str
        +esta_proximo(horas: int) bool
        +marcar_enviado() bool
    }

    ModelBase <|-- Usuario : hereda
    ModelBase <|-- Agenda : hereda
    ModelBase <|-- Categoria : hereda
    ModelBase <|-- Actividad : hereda
    ModelBase <|-- Evento : hereda
    ModelBase <|-- Tarea : hereda
    ModelBase <|-- Recordatorio : hereda

    Usuario "1" --> "0..*" Agenda : posee
    Agenda "1" --> "0..*" Actividad : organiza
    Categoria "1" --> "0..*" Actividad : clasifica
    Actividad "1" --> "0..*" Recordatorio : tiene
    Actividad "1" <|-- "0..1" Evento : especializa
    Actividad "1" <|-- "0..1" Tarea : especializa
```

## Cardinalidades y Relaciones

1. **Usuario (1) — (0..*) Agenda**: Un usuario registrado puede administrar una o múltiples agendas personales (ej. Personal, Trabajo, Estudios).
2. **Agenda (1) — (0..*) Actividad**: Una agenda contiene múltiples actividades planificadas.
3. **Categoria (1) — (0..*) Actividad**: Cada actividad pertenece a una categoría (ej. Salud, Trabajo, Estudio, Hogar).
4. **Actividad (1) — (0..1) Evento / Tarea**: `Evento` y `Tarea` especializan a `Actividad` añadiendo atributos y comportamientos propios (ubicación/asistentes para eventos; porcentaje de avance/completado para tareas).
5. **Actividad (1) — (0..*) Recordatorio**: Una actividad puede tener cero o múltiples recordatorios con fecha/hora de alerta y mensaje personalizado.
6. **ModelBase**: Clase base del ORM Peewee de la cual heredan todos los modelos de persistencia.
