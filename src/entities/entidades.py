from abc import ABC, abstractmethod
from collections.abc import Sequence

import pygame


class EntidadBase(ABC):
    """Entidad con posición subpíxel, velocidad y una caja de colisión."""

    def __init__(self, x: float, y: float, ancho: int, alto: int) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.hitbox = pygame.Rect(round(x), round(y), ancho, alto)

    @abstractmethod
    def actualizar(self, dt: float, solidos: Sequence[pygame.Rect]) -> None:
        """Actualiza la entidad con el tiempo transcurrido en segundos."""

    def mover_con_colisiones(self, dt: float, solidos: Sequence[pygame.Rect]) -> None:
        ancho, alto = self.hitbox.size
        destino_x = self.x + self.vx * dt
        choque_x = False
        for muro in solidos:
            if self.y >= muro.bottom or self.y + alto <= muro.top:
                continue
            if self.vx > 0 and self.x + ancho <= muro.left <= destino_x + ancho:
                destino_x = muro.left - ancho
                choque_x = True
            elif self.vx < 0 and destino_x <= muro.right <= self.x:
                destino_x = muro.right
                choque_x = True
        if choque_x:
            self.vx = 0.0
        self.x = destino_x

        destino_y = self.y + self.vy * dt
        choque_y = False
        for muro in solidos:
            if self.x >= muro.right or self.x + ancho <= muro.left:
                continue
            if self.vy > 0 and self.y + alto <= muro.top <= destino_y + alto:
                destino_y = muro.top - alto
                choque_y = True
            elif self.vy < 0 and destino_y <= muro.bottom <= self.y:
                destino_y = muro.bottom
                choque_y = True
        if choque_y:
            self.vy = 0.0
        self.y = destino_y

        self.hitbox.topleft = (round(self.x), round(self.y))


class JugadorFisico(EntidadBase):
    VELOCIDAD = 200.0
    GRAVEDAD = 960.0
    TAMANO = (56, 56)

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, *self.TAMANO)

    def actualizar(self, dt: float, solidos: Sequence[pygame.Rect]) -> None:
        teclas = pygame.key.get_pressed()
        izquierda = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
        derecha = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]
        self.vx = (derecha - izquierda) * self.VELOCIDAD
        self.vy += self.GRAVEDAD * dt
        self.mover_con_colisiones(dt, solidos)
