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
- **Diagrama de Clases UML**: disponible en [`diagrama_clases.md`](diagrama_clases.md).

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
4. Configurar el archivo `.env` en la raíz del proyecto (puedes copiar `.env.example`):
   ```env
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_NAME=agenda_inteligente
   DB_USER=root
   DB_PASSWORD=
   ```

## Procedimiento de Creación de Base de Datos
1. Iniciar **WampServer** y verificar que el icono esté en **verde** (MySQL activo en puerto `3306`).
2. Puedes crear la base de datos y tablas de dos formas:
   - **Manual (phpMyAdmin):** Abrir `http://localhost/phpmyadmin`, importar y ejecutar `datos/sql/01_ddl_agenda.sql` y luego `datos/sql/02_dml_inicial.sql`.
   - **Automática:** Al ejecutar `python main.py`, la aplicación crea automáticamente la base de datos `agenda_inteligente` (si no existe), las tablas mediante Peewee y los datos iniciales.

## Usuario Inicial
Al iniciar por primera vez, el sistema crea automáticamente un usuario administrador con contraseña cifrada mediante BCrypt:
- **Usuario:** `admin`
- **Contraseña:** `Admin123`

## Instrucciones de Ejecución
Desde la terminal integrada de VS Code (con el entorno virtual activado):
```bash
python main.py
```
El programa iniciará solicitando autenticación en el menú de **Login** antes de permitir el acceso al **Menú Principal**.
