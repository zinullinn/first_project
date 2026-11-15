"""Database connection and repeatable TSIS1 schema initialization."""

from pathlib import Path

import psycopg2

from config import get_database_config


def connect():
    return psycopg2.connect(**get_database_config())


def initialize_database():
    folder = Path(__file__).resolve().parent
    with connect() as connection, connection.cursor() as cursor:
        for script in ("schema.sql", "functions.sql", "procedures.sql"):
            cursor.execute((folder / script).read_text(encoding="utf-8"))
