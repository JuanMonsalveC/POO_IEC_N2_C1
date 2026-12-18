"""Configuración de conexión a la base de datos MySQL mediante Peewee."""

import os
import pymysql
from dotenv import load_dotenv
from peewee import MySQLDatabase

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "agenda_inteligente")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

db = MySQLDatabase(
    DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    charset="utf8mb4",
)


def asegurar_base_datos() -> None:
    """Crea la base de datos en MySQL si aún no existe."""
    conn = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
        conn.commit()
    finally:
        conn.close()


def conectar() -> None:
    """Abre la conexión a la base de datos si está cerrada."""
    asegurar_base_datos()
    if db.is_closed():
        db.connect(reuse_if_open=True)


def cerrar_conexion() -> None:
    """Cierra la conexión a la base de datos si está abierta."""
    if not db.is_closed():
        db.close()


def inicializar_tablas(modelos: list) -> None:
    """Crea las tablas de los modelos indicados si no existen."""
    conectar()
    db.create_tables(modelos, safe=True)
