import math
import os
import pygame
from src.config import resolver_ruta, SCREEN_HEIGHT
from src.entities.personaje import Personaje


class Jugador(Personaje):
    """
    Jugador controlado por el usuario con física independiente de la tasa de fotogramas.
    Velocidad expresada en píxeles por segundo (por defecto 200 px/s).
    """

    VELOCIDAD_DEFECTO: float = 200.0

    def __init__(
        self,
        x: float,
        y: float,
        velocidad: float = VELOCIDAD_DEFECTO,
        imagen_path: str = "assets/heroe.png",
    ) -> None:
        super().__init__(x, y, velocidad)
        self.imagen_path = imagen_path
        self.imagen = self._cargar_imagen(imagen_path)
        # Rect usado para colisiones y renderizado (topleft sincronizado con x, y)
        self.rect = self.imagen.get_rect(topleft=(int(round(self.x)), int(round(self.y))))

    def _cargar_imagen(self, ruta: str) -> pygame.Surface:
        """Carga y escala la textura a 128x128 con respaldo procedimental si no se encuentra."""
        ruta_resuelta = resolver_ruta(ruta)
        try:
            if os.path.exists(ruta_resuelta):
                img = pygame.image.load(ruta_resuelta)
                if pygame.display.get_surface() is not None:
                    img = img.convert_alpha()
                return pygame.transform.scale(img, (128, 128))
        except Exception as e:
            print(f"[Aviso] Error al cargar textura de héroe '{ruta}': {e}")

        # Textura procedural de respaldo
        superficie = pygame.Surface((128, 128), pygame.SRCALPHA)
        pygame.draw.rect(superficie, (40, 130, 220), (0, 0, 128, 128), border_radius=12)
        pygame.draw.circle(superficie, (255, 255, 255), (64, 45), 22)
        pygame.draw.rect(superficie, (255, 255, 255), (44, 75, 40, 45), border_radius=6)
        return superficie

    def actualizar_posicion(self, nueva_x: float, nueva_y: float) -> None:
        """Actualiza las coordenadas flotantes y sincroniza la hitbox rect de Pygame."""
        self.x = float(nueva_x)
        self.y = float(nueva_y)
        self.rect.topleft = (int(round(self.x)), int(round(self.y)))

    def manejar_entrada_teclas(self, dt: float) -> None:
        """
        Actualiza las coordenadas según las teclas presionadas (Flechas o WASD)
        usando desplazamiento independiente del framerate: velocidad * dt (200 * dt px).
        """
        keys = pygame.key.get_pressed()

        dir_x = 0.0
        dir_y = 0.0

        # Dirección horizontal
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dir_x -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dir_x += 1.0

        # Dirección vertical
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dir_y -= 1.0
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dir_y += 1.0

        # Normalización diagonal para mantener rapidez constante en todas direcciones
        if dir_x != 0.0 and dir_y != 0.0:
            factor = 1.0 / math.sqrt(2.0)
            dir_x *= factor
            dir_y *= factor

        # Integración física basada en Delta Time (píxeles/segundo * segundos)
        desplazamiento = self.velocidad * dt
        self.x += dir_x * desplazamiento
        self.y += dir_y * desplazamiento

        # Limitar dentro de los límites verticales visibles
        self.y = max(0.0, min(self.y, float(SCREEN_HEIGHT - 128)))
        self.rect.topleft = (int(round(self.x)), int(round(self.y)))

    def actualizar(self, dt: float) -> None:
        """Actualiza el movimiento del jugador para el frame actual."""
        self.manejar_entrada_teclas(dt)
