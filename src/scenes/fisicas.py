from typing import Any, List

import pygame

from src.config import (
    COLOR_RESALTE,
    COLOR_TEXTO,
    FUENTE_HUD,
    FUENTE_INFO,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)
from src.entities.entidades import JugadorFisico
from src.scenes.base import EscenaBase


class EscenaNivel1Fisicas(EscenaBase):
    """Variante lateral del nivel 1 para practicar gravedad y colisiones."""

    INICIO = (80.0, 120.0)

    def __init__(self, gestor: Any) -> None:
        super().__init__(gestor)
        self.jugador = JugadorFisico(*self.INICIO)
        self.sprite = pygame.transform.smoothscale(gestor.jugador.imagen, self.jugador.TAMANO)
        suelo_y = SCREEN_HEIGHT - 60
        self.suelo = pygame.Rect(0, suelo_y, SCREEN_WIDTH, 60)
        self.muro = pygame.Rect(SCREEN_WIDTH // 2, suelo_y - 160, 48, 160)
        self.solidos = [
            self.suelo,
            self.muro,
            pygame.Rect(-1, 0, 1, SCREEN_HEIGHT),
            pygame.Rect(SCREEN_WIDTH, 0, 1, SCREEN_HEIGHT),
        ]

    def al_entrar(self, **datos: Any) -> None:
        super().al_entrar(**datos)
        self.jugador = JugadorFisico(*self.INICIO)
        pygame.display.set_caption("Leyendas de la Cripta - Actividad 27")

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type != pygame.KEYDOWN:
                continue
            if evento.key == pygame.K_ESCAPE:
                self.gestor.cambiar_escena("MENU", **self.datos_entrada)
                return
            if evento.key == pygame.K_r:
                self.jugador = JugadorFisico(*self.INICIO)

    def actualizar(self, dt: float) -> None:
        self.jugador.actualizar(dt, self.solidos)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        pantalla.fill((20, 22, 31))
        pygame.draw.rect(pantalla, (67, 70, 84), self.suelo)
        pygame.draw.rect(pantalla, (140, 107, 64), self.muro)
        pantalla.blit(self.sprite, self.jugador.hitbox)
        pygame.draw.rect(pantalla, COLOR_RESALTE, self.jugador.hitbox, width=1)
        titulo = FUENTE_HUD.render("Actividad 27 — Gravedad y colisiones", True, COLOR_RESALTE)
        controles = FUENTE_INFO.render(
            "Flechas o A/D para mover  |  R para reiniciar  |  ESC para volver",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(titulo, (24, 20))
        pantalla.blit(controles, (24, 48))
