import os
import sqlite3
from typing import Optional, Tuple


def init_db(db_path: str) -> sqlite3.Connection:
    """Inicializa la base de datos SQLite y asegura la tabla jugador con soporte de nivel."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS jugador (
            id INTEGER PRIMARY KEY,
            x REAL,
            y REAL,
            nivel INTEGER DEFAULT 1
        )
        """
    )
    # Migración defensiva: asegurar columna 'nivel' en bases de datos existentes
    cur.execute("PRAGMA table_info(jugador)")
    columnas = [col[1] for col in cur.fetchall()]
    if "nivel" not in columnas:
        cur.execute("ALTER TABLE jugador ADD COLUMN nivel INTEGER DEFAULT 1")
    conn.commit()
    return conn


def guardar_posicion(conn: sqlite3.Connection, jugador, nivel: int = 1):
    """Guarda la posición del jugador y el nivel actual en la tabla `jugador`."""
    cur = conn.cursor()
    cur.execute(
        "INSERT OR REPLACE INTO jugador (id, x, y, nivel) VALUES (1, ?, ?, ?)",
        (float(jugador.x), float(jugador.y), int(nivel)),
    )
    conn.commit()
    print(f"[BD] Partida guardada -> Nivel {nivel} en ({jugador.x:.1f}, {jugador.y:.1f})")


def cargar_partida(conn: sqlite3.Connection) -> Optional[Tuple[float, float, int]]:
    """Carga la posición y nivel guardados si existen; devuelve (x, y, nivel) o None."""
    cur = conn.cursor()
    cur.execute("SELECT x, y, nivel FROM jugador WHERE id = 1")
    row = cur.fetchone()
    if row:
        nivel = int(row[2]) if len(row) > 2 and row[2] is not None else 1
        return (float(row[0]), float(row[1]), nivel)
    return None
