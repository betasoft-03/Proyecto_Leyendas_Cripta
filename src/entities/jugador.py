import os
import pygame
from src.config import resolver_ruta, SCREEN_HEIGHT
from src.entities.personaje import Personaje


class Jugador(Personaje):
    """Jugador controlado por el usuario. Contiene imagen para renderizar y rect para colisiones."""
    def __init__(self, x: float, y: float, velocidad: float, imagen_path: str = "assets/heroe.png"):
        super().__init__(x, y, velocidad)
        self.imagen_path = imagen_path
        self.imagen = self._cargar_imagen(imagen_path)
        # Rect usado para colisiones y renderizado (topleft corresponde a x, y)
        self.rect = self.imagen.get_rect(topleft=(int(x), int(y)))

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

    def actualizar_posicion(self, nueva_x: float, nueva_y: float):
        """Actualiza las coordenadas reales y sincroniza la hitbox rect de Pygame."""
        self.x = nueva_x
        self.y = nueva_y
        self.rect.topleft = (int(self.x), int(self.y))

    def manejar_entrada_teclas(self):
        """Actualiza las coordenadas según las teclas presionadas (Flechas o WASD)."""
        keys = pygame.key.get_pressed()

        # Movimiento horizontal
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.velocidad
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.velocidad

        # Movimiento vertical
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.velocidad
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.velocidad

        # Limitar dentro de los límites verticales visibles
        self.y = max(0, min(self.y, SCREEN_HEIGHT - 128))
        self.rect.topleft = (int(self.x), int(self.y))
