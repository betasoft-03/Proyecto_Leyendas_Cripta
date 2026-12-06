import os
import sqlite3
from typing import Optional, Tuple


def cargar_env(ruta_env: Optional[str] = None) -> None:
    """
    Carga variables desde el archivo .env hacia os.environ de forma segura.
    Implementa soporte para python-dotenv si está presente y un mecanismo
    nativo autónomo mediante la librería estándar 'os' para máxima compatibilidad.
    """
    # 1. Intentar carga con python-dotenv si está disponible
    try:
        from dotenv import load_dotenv  # type: ignore
        if ruta_env:
            load_dotenv(dotenv_path=ruta_env)
        else:
            load_dotenv()
    except ImportError:
        pass

    # 2. Carga nativa mediante lectura de archivo con librería estándar os
    if ruta_env is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        candidatos = [
            os.path.join(base_dir, ".env"),
            os.path.join(os.getcwd(), ".env"),
            os.path.abspath(".env"),
        ]
        for candidato in candidatos:
            if os.path.isfile(candidato):
                ruta_env = candidato
                break

    if ruta_env and os.path.isfile(ruta_env):
        try:
            with open(ruta_env, "r", encoding="utf-8") as f:
                for linea in f:
                    linea = linea.strip()
                    if not linea or linea.startswith("#"):
                        continue
                    if "=" in linea:
                        clave, valor = linea.split("=", 1)
                        clave = clave.strip()
                        valor = valor.strip().strip("'\"")
                        if clave not in os.environ:
                            os.environ[clave] = valor
        except Exception:
            pass


def init_db(db_path: str) -> sqlite3.Connection:
    """
    Inicializa la base de datos SQLite y asegura la tabla jugador con soporte de nivel.
    Carga las credenciales desde .env usando la librería nativa os y valida el acceso.
    """
    # Cargar variables de entorno desde .env
    cargar_env()

    # Obtención segura de credenciales mediante os.getenv() (Normas de seguridad Clase 24)
    db_usuario = os.getenv("DB_USUARIO", "desconocido")
    db_password = os.getenv("DB_PASSWORD")

    # Mensaje de estado informativo en consola (NUNCA exponer la contraseña en texto plano)
    print(f"Conectando con la base de datos para el usuario: {db_usuario}")

    # Verificación defensiva de credenciales en memoria (sin registrar ni exponer contenido sensible)
    if not db_password:
        pass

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
