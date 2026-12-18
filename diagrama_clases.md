# Diagrama de Clases UML - Agenda Personal Inteligente

![Diagrama de Clases UML](diagrama_clases.svg)

```mermaid
classDiagram
    class ModelBase {
        <<abstract>>
        +obtener_resumen() str
    }

    class Usuario {
        +int id
        +str nombre
        +str username
        +str correo
        +str password_hash
        +str rol
        +bool activo
        +datetime creado_en
        +es_admin bool
        +esta_activo() bool
        +obtener_resumen() str
    }

    class Agenda {
        +int id
        +str nombre
        +str descripcion
        +Usuario usuario
        +bool activa
        +contar_actividades() int
        +obtener_resumen() str
    }

    class Categoria {
        +int id
        +str nombre
        +str descripcion
        +bool activa
        +obtener_resumen() str
    }

    class Actividad {
        +int id
        +str titulo
        +str descripcion
        +date fecha
        +str hora
        +str prioridad
        +str estado
        +str tipo
        +str patron_recurrencia
        +Agenda agenda
        +Categoria categoria
        +bool activa
        +reprogramar(nueva_fecha: date, nueva_hora: str) None
        +cambiar_estado(nuevo_estado: str) None
        +es_vencida(referencia: date | None) bool
        +es_proxima(dias: int, referencia: date | None) bool
        +generar_siguiente_ocurrencia(dia_original: int | None) date | None
        +obtener_resumen() str
    }

    class Evento {
        +int id
        +Actividad actividad
        +str ubicacion
        +str asistentes
        +bool asistencia_confirmada
        +confirmar_asistencia(asistentes_actualizados: str | None) None
        +obtener_resumen() str
    }

    class Tarea {
        +int id
        +Actividad actividad
        +int porcentaje_avance
        +bool completada
        +esta_completada bool
        +actualizar_avance(porcentaje: int) None
        +marcar_completada() None
        +obtener_resumen() str
    }

    class Recordatorio {
        +int id
        +Actividad actividad
        +datetime fecha_hora_alerta
        +str mensaje
        +bool enviado
        +bool activo
        +esta_proximo(horas: int, referencia: datetime | None) bool
        +marcar_enviado() None
        +obtener_resumen() str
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
    Actividad "1" --> "0..1" Evento : detalle 1:1
    Actividad "1" --> "0..1" Tarea : detalle 1:1

    note for Usuario "La lógica de login, hash y verificación\nBCrypt vive en negocio/negocio_usuario.py"
```

## Cardinalidades y Relaciones

1. **Usuario (1) — (0..*) Agenda**: Un usuario registrado puede administrar una o múltiples agendas personales (ej. Personal, Trabajo, Estudios).
2. **Agenda (1) — (0..*) Actividad**: Una agenda contiene múltiples actividades planificadas.
3. **Categoria (1) — (0..*) Actividad**: Cada actividad pertenece a una categoría (ej. Salud, Trabajo, Estudio, Hogar).
4. **Actividad (1) — (0..1) Evento / Tarea**: Asociación 1 a 0..1 mediante clave foránea única (`unique=True`). En el código son modelos ORM separados que heredan de `ModelBase`, no de `Actividad`.
5. **Actividad (1) — (0..*) Recordatorio**: Una actividad puede tener cero o múltiples recordatorios con fecha/hora de alerta y mensaje personalizado.
6. **ModelBase**: Clase base del ORM Peewee de la cual heredan todos los modelos de persistencia. Los campos ORM son públicos (`+`).
7. **Autenticación y seguridad**: La lógica de login, generación de hash BCrypt, verificación de contraseñas y control de acceso por rol reside en la capa de negocio (`negocio/negocio_usuario.py`), no en el modelo `Usuario`.
8. **Encapsulamiento**: `Usuario.es_admin` y `Tarea.esta_completada` son propiedades de solo lectura (`@property`), y `Tarea.actualizar_avance()` garantiza el rango `[0, 100]` sincronizado con `completada`.
