import sqlite3
from pathlib import Path

DB_PATH = Path("haven_lodge.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS room_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                nightly_rate REAL NOT NULL CHECK (nightly_rate > 0),
                max_guests INTEGER NOT NULL CHECK (max_guests > 0),
                amenities TEXT NOT NULL,
                photo_url TEXT
            );

            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT NOT NULL UNIQUE,
                room_type_id INTEGER NOT NULL,
                floor INTEGER NOT NULL DEFAULT 1,
                status TEXT NOT NULL DEFAULT 'available',
                FOREIGN KEY (room_type_id) REFERENCES room_types (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id INTEGER NOT NULL,
                guest_name TEXT NOT NULL,
                check_in DATE NOT NULL,
                check_out DATE NOT NULL,
                guests INTEGER NOT NULL CHECK (guests > 0),
                status TEXT NOT NULL DEFAULT 'confirmed',
                CHECK (check_out > check_in),
                FOREIGN KEY (room_id) REFERENCES rooms (id) ON DELETE CASCADE
            );
            """
        )

        columns = [
            row["name"]
            for row in conn.execute("PRAGMA table_info(room_types)").fetchall()
        ]
        if "photo_url" not in columns:
            conn.execute("ALTER TABLE room_types ADD COLUMN photo_url TEXT")

        conn.commit()
    finally:
        conn.close()