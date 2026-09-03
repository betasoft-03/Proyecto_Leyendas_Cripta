import os
import pygame

# Inicialización básica para fuentes y pantalla
pygame.init()
pygame.font.init()

# Dimensiones y rendimiento
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Paleta cromática atmosférica
COLOR_FONDO_DEFECTO = (20, 20, 24)
COLOR_TEXTO = (240, 240, 245)
COLOR_RESALTE = (230, 180, 50)
COLOR_EXITO = (60, 210, 120)
COLOR_PELIGRO = (230, 60, 60)

# Fuentes del sistema
FUENTE_TITULO = pygame.font.SysFont("consolas", 36, bold=True)
FUENTE_HUD = pygame.font.SysFont("consolas", 18, bold=True)
FUENTE_INFO = pygame.font.SysFont("consolas", 15)

# Directorio base del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolver_ruta(ruta_relativa: str) -> str:
    """Devuelve la ruta absoluta normalizada a partir de la raíz del proyecto."""
    return os.path.normpath(os.path.join(BASE_DIR, ruta_relativa))
