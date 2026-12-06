import os
from typing import Optional
import pygame
from src.config import resolver_ruta
from src.entities.personaje import Personaje


class Enemigo(Personaje):
    """
    Enemigo con hitbox invisible para colisiones y patrullaje vertical autónomo
    independiente del framerate (velocidad en píxeles por segundo, por defecto 150 px/s).
    """

    VELOCIDAD_DEFECTO: float = 150.0

    def __init__(
        self,
        x: float,
        y: float,
        velocidad: float = VELOCIDAD_DEFECTO,
        imagen_path: str = "assets/enemigo.png",
        min_y: float = 50.0,
        max_y: float = 422.0,
    ) -> None:
        super().__init__(x, y, velocidad)
        # Hitbox invisible de Pygame definida con tamaño 128x128
        self.hitbox = pygame.Rect(int(round(self.x)), int(round(self.y)), 128, 128)
        self.direccion: int = 1  # 1: descendente, -1: ascendente
        self.min_y: float = float(min_y)
        self.max_y: float = float(max_y)
        self.imagen = self._cargar_imagen(imagen_path)

    def _cargar_imagen(self, ruta: str) -> Optional[pygame.Surface]:
        """Carga y escala la textura a 128x128 píxeles si el archivo existe."""
        ruta_resuelta = resolver_ruta(ruta)
        try:
            if os.path.exists(ruta_resuelta):
                img = pygame.image.load(ruta_resuelta)
                if pygame.display.get_surface() is not None:
                    img = img.convert_alpha()
                return pygame.transform.scale(img, (128, 128))
        except Exception as e:
            print(f"[Aviso] Error al cargar textura de enemigo '{ruta}': {e}")
        return None

    def actualizar_patrullaje(self, dt: float) -> None:
        """
        Ejecuta el patrullaje vertical autónomo usando velocidad * dt (150 * dt px)
        con rebote preciso en los límites verticales.
        """
        if self.velocidad > 0.0:
            self.y += self.velocidad * self.direccion * dt

            # Rebote en los límites verticales reflejando el exceso para consistencia entre FPS
            if self.y >= self.max_y:
                exceso = self.y - self.max_y
                self.y = max(self.min_y, self.max_y - exceso)
                self.direccion = -1
            elif self.y <= self.min_y:
                exceso = self.min_y - self.y
                self.y = min(self.max_y, self.min_y + exceso)
                self.direccion = 1

        # Sincronización estricta de la hitbox de Pygame
        self.hitbox.topleft = (int(round(self.x)), int(round(self.y)))

    def actualizar(self, dt: float) -> None:
        """Actualiza la lógica física del enemigo para el frame actual."""
        self.actualizar_patrullaje(dt)

    def dibujar(self, superficie: pygame.Surface, depurar_hitbox: bool = False) -> None:
        """Renderiza la imagen del enemigo o su hitbox como salvaguarda."""
        if self.imagen:
            superficie.blit(self.imagen, (int(round(self.x)), int(round(self.y))))
        else:
            pygame.draw.rect(superficie, (180, 45, 45), self.hitbox, border_radius=10)

        if depurar_hitbox:
            pygame.draw.rect(superficie, (255, 30, 30), self.hitbox, 2)
