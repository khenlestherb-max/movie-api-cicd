import os
import sqlite3

# The database path can be changed with the DB_PATH environment variable
DB_NAME = os.getenv("DB_PATH", "movies.db")


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            director TEXT NOT NULL,
            year INTEGER NOT NULL,
            status TEXT NOT NULL,
            rating INTEGER
        )
    """)
    conn.commit()
    conn.close()