# Agenda Personal Inteligente

Aplicación de consola modular orientada a objetos para la planificación, organización y seguimiento de actividades personales (actividades generales, eventos, tareas, categorías, agendas y recordatorios), con persistencia en MySQL mediante **ORM Peewee**, autenticación obligatoria, contraseñas protegidas con **BCrypt** y ocultamiento de ingreso mediante **Maskpass**.

## Integrantes
- **Juan Monsalve** (Sección IEC-N2-C1)

## Descripción General
El sistema implementa una arquitectura multicapa estricta (`auxiliares`, `datos`, `negocio`, `presentacion`) y cubre:
- **Gestión de Usuarios** y control de acceso mediante **Login obligatorio**.
- **Seguridad**: hash de contraseñas con **BCrypt** y entrada oculta con **Maskpass**.
- **Gestión de Agendas y Categorías** para organizar actividades.
- **CRUD Completo** para `Usuario`, `Agenda`, `Categoria`, `Actividad`, `Evento`, `Tarea` y `Recordatorio`.
- **Planificación y Seguimiento**:
  - Consulta de actividades **pendientes**, **próximas** y **vencidas**.
  - Reprogramación de fecha y hora.
  - Generación automática de la siguiente ocurrencia al completar actividades recurrentes (`DIARIO`, `SEMANAL`, `MENSUAL`, `ANUAL`).
  - Confirmación de asistencia en **Eventos** y seguimiento de porcentaje de avance en **Tareas**.
  - Alertas de **Recordatorios** próximos.
- **Diagrama de Clases UML**: disponible en [`diagrama_clases.md`](diagrama_clases.md) y su versión visual en [`diagrama_clases.svg`](diagrama_clases.svg).

![Diagrama de Clases UML](diagrama_clases.svg)

## Encapsulamiento y Seguridad (POO)
- Los campos de los modelos Peewee se mantienen públicos (`+`) por compatibilidad con el ORM.
- Las **invariantes de negocio** se encapsulan en métodos y propiedades de solo lectura:
  - `Tarea.actualizar_avance(porcentaje)` garantiza que `porcentaje_avance` permanezca en `[0, 100]` y mantiene sincronizado `completada`; `Tarea.esta_completada` expone ese estado como propiedad de solo lectura.
  - `Usuario.es_admin` y `Usuario.esta_activo()` encapsulan las consultas de rol y estado sin exponer `password_hash` en `obtener_resumen()`.
  - La lógica de **hash y verificación BCrypt** no reside en el modelo `Usuario`, sino encapsulada en la capa de negocio (`negocio/negocio_usuario.py`).
- **Control de acceso por rol**:
  - `ADMIN`: acceso completo a **Gestión de Usuarios** (listar, crear, buscar, actualizar, cambiar roles y deshabilitar), con protección que impide deshabilitarse a sí mismo o degradar/deshabilitar al último `ADMIN` activo.
  - `USUARIO`: acceso únicamente a **Mi perfil** (ver y editar su propio nombre, correo y contraseña; nunca puede cambiar su rol ni ver/modificar a otros usuarios).

## Estructura del Proyecto
```text
POO_IEC_N2_C1/
├── auxiliares/          # Constantes, mensajes, opciones de menú y validaciones
├── datos/
│   ├── conexion.py      # Conexión MySQL con Peewee y variables de entorno (.env)
│   ├── model_base.py    # Clase base ModelBase heredada por todos los modelos
│   ├── modelos/         # Modelos ORM Peewee
│   ├── repositorio/     # Repositorios basados en funciones (save, listado, búsquedas)
│   └── sql/             # Scripts DDL y DML de base de datos
├── negocio/             # Reglas de negocio, validaciones y coordinación entre capas
├── presentacion/        # Menús de consola, PrettyTable y Maskpass
├── diagrama_clases.md   # Diagrama UML con cardinalidades y métodos
├── main.py              # Punto de entrada (inicializa BD y ejecuta login)
├── requirements.txt     # Dependencias del proyecto
├── .env.example         # Plantilla de configuración de base de datos
└── README.md
```

## Dependencias
- Python 3.10 o superior (probado en Python 3.12)
- WampServer (MySQL / MariaDB)
- Librerías Python (`requirements.txt`):
  - `peewee`
  - `PyMySQL`
  - `cryptography`
  - `python-dotenv`
  - `bcrypt`
  - `maskpass`
  - `prettytable`

## Procedimiento de Instalación
1. Clonar el repositorio:
   ```bash
   git clone https://github.com/JuanMonsalveC/POO_IEC_N2_C1.git
   cd POO_IEC_N2_C1
   ```
2. Crear y activar entorno virtual (opcional pero recomendado en VS Code):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Configurar el archivo `.env` en la raíz del proyecto (este archivo **no se versiona** en Git por seguridad):
   ```powershell
   Copy-Item .env.example .env
   ```
   Luego editar `.env` y completar con los datos de tu entorno:
   ```env
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_NAME=agenda_inteligente
   DB_USER=root
   DB_PASSWORD=

   # Credenciales opcionales del administrador inicial (solo si la BD está vacía)
   ADMIN_USER=admin
   ADMIN_PASSWORD=TuPasswordSegura123
   ```

## Procedimiento de Creación de Base de Datos
1. Iniciar **WampServer** y verificar que el icono esté en **verde** (MySQL activo en puerto `3306`).
2. Elegir **una sola** de las siguientes opciones (no mezclar ambas en una base de datos que ya contenga datos):
   - **Opción A — Automática (recomendada):** Ejecutar `python main.py`. La aplicación crea automáticamente la base de datos `agenda_inteligente` (si no existe), las tablas mediante Peewee con motor **`InnoDB`** y los datos iniciales (categorías y usuario administrador inicial).
   - **Opción B — Manual (phpMyAdmin):** Abrir `http://localhost/phpmyadmin`, importar y ejecutar `datos/sql/01_ddl_agenda.sql` y luego `datos/sql/02_dml_inicial.sql`.
3. **Advertencia de migración MyISAM -> InnoDB:** Si ya existe una base de datos previa creada por una versión anterior del proyecto con tablas `MyISAM`, debe **borrarse y recrearse** antes de ejecutar `python main.py`, ya que `create_tables(..., safe=True)` no migra el motor de tablas existentes a `InnoDB` (necesario para transacciones atómicas y claves foráneas).

## Usuario Inicial y Roles
Al iniciar por primera vez sobre una base de datos sin usuarios, el sistema crea automáticamente el usuario administrador inicial con contraseña cifrada mediante **BCrypt**, leyendo las variables opcionales `ADMIN_USER` y `ADMIN_PASSWORD` desde `.env` (nunca se imprime la contraseña en consola).
- Si no defines esas variables en `.env` (o si ejecutas el proyecto recién clonado sin `.env`), se usan los valores por defecto documentados en `.env.example`.
- El valor por defecto de `ADMIN_PASSWORD` es **solo para entorno de desarrollo** y debe cambiarse antes del primer arranque en cualquier entorno compartido.

## Instrucciones de Ejecución
Desde la terminal integrada de VS Code (con el entorno virtual activado):
```bash
python main.py
```
El programa iniciará solicitando autenticación en el menú de **Login** antes de permitir el acceso al **Menú Principal**.

## Limitaciones Conocidas
- **Recurrencia mensual / anual en fin de mes**: Al no almacenar una columna `dia_original` en la base de datos, las actividades mensuales creadas para los días `29`, `30` o `31` que cruzan un mes más corto se ajustan al último día real de ese mes y mantienen ese día en las ocurrencias posteriores (por ejemplo: `31 ene -> 28 feb -> 28 mar`). El mismo comportamiento aplica al `29 de febrero` en recurrencias anuales (`29 feb -> 28 feb -> 28 feb`).
