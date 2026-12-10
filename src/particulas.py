from dataclasses import dataclass
from math import cos, sin, tau
from random import uniform

import pygame


@dataclass(slots=True)
class Particula:
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    vida: float = 0.0
    duracion: float = 0.0


class EmisorParticulas:
    def __init__(self, tamano_pantalla: tuple[int, int]) -> None:
        self.particulas = [Particula() for _ in range(100)]
        self.capa = pygame.Surface(tamano_pantalla, pygame.SRCALPHA)

    def limpiar(self) -> None:
        for particula in self.particulas:
            particula.vida = 0.0

    def emitir(self, posicion: tuple[int, int], cantidad: int) -> None:
        for particula in self.particulas:
            if cantidad <= 0:
                return
            if particula.vida > 0:
                continue
            angulo = uniform(0.0, tau)
            velocidad = uniform(80.0, 240.0)
            particula.x, particula.y = posicion
            particula.vx = cos(angulo) * velocidad
            particula.vy = sin(angulo) * velocidad
            particula.duracion = uniform(0.25, 0.65)
            particula.vida = particula.duracion
            cantidad -= 1

    def actualizar(self, dt: float) -> None:
        for particula in self.particulas:
            if particula.vida > 0:
                particula.vida = max(0.0, particula.vida - dt)
                particula.vy += 270 * dt
                particula.x += particula.vx * dt
                particula.y += particula.vy * dt

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.capa.fill((0, 0, 0, 0))
        for particula in self.particulas:
            if particula.vida > 0:
                alfa = round(255 * particula.vida / particula.duracion)
                centro = (round(particula.x), round(particula.y))
                pygame.draw.circle(self.capa, (255, 172, 69, alfa), centro, 4)
        pantalla.blit(self.capa, (0, 0))
