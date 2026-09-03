import pygame
from src.config import (
    SCREEN_WIDTH,
    FUENTE_TITULO,
    FUENTE_HUD,
    FUENTE_INFO,
    COLOR_PELIGRO,
    COLOR_EXITO,
    COLOR_TEXTO,
    COLOR_RESALTE,
)
from src.scenes.base import Escena


class EscenaGameOver(Escena):
    """Pantalla tras colisión con un enemigo."""
    def __init__(self, gestor, nivel_origen: int):
        super().__init__(gestor)
        self.nivel_origen = nivel_origen

    def manejar_evento(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                from src.scenes.levels import Nivel1, Nivel2
                self.gestor.jugador.actualizar_posicion(50, 300)
                if self.nivel_origen == 1:
                    self.gestor.cambiar_escena(Nivel1(self.gestor))
                else:
                    self.gestor.cambiar_escena(Nivel2(self.gestor))
            elif event.key == pygame.K_ESCAPE:
                self.gestor.running = False

    def dibujar(self, pantalla: pygame.Surface):
        pantalla.fill((15, 8, 10))

        tit = FUENTE_TITULO.render("¡HAS CAÍDO EN LA CRIPTA!", True, COLOR_PELIGRO)
        pantalla.blit(tit, (SCREEN_WIDTH // 2 - tit.get_width() // 2, 200))

        sub = FUENTE_HUD.render(
            f"Fuiste interceptado por el guardián en el Nivel {self.nivel_origen}",
            True,
            COLOR_TEXTO
        )
        pantalla.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 270))

        inst = FUENTE_INFO.render(
            "Presiona [R] para reintentar el nivel  |  [ESC] para salir",
            True,
            COLOR_RESALTE
        )
        pantalla.blit(inst, (SCREEN_WIDTH // 2 - inst.get_width() // 2, 350))


class EscenaVictoria(Escena):
    """Pantalla al completar el Nivel 2 de la cripta."""
    def __init__(self, gestor):
        super().__init__(gestor)

    def manejar_evento(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                from src.scenes.levels import Nivel1
                self.gestor.jugador.actualizar_posicion(50, 300)
                self.gestor.cambiar_escena(Nivel1(self.gestor))
            elif event.key == pygame.K_ESCAPE:
                self.gestor.running = False

    def dibujar(self, pantalla: pygame.Surface):
        pantalla.fill((10, 20, 16))

        tit = FUENTE_TITULO.render("¡LEYENDAS DE LA CRIPTA SUPERADO!", True, COLOR_EXITO)
        pantalla.blit(tit, (SCREEN_WIDTH // 2 - tit.get_width() // 2, 200))

        sub = FUENTE_HUD.render(
            "Has escapado con vida de las profundidades de la cripta.",
            True,
            COLOR_TEXTO
        )
        pantalla.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 270))

        inst = FUENTE_INFO.render(
            "Presiona [R] para jugar de nuevo  |  [ESC] para salir",
            True,
            COLOR_RESALTE
        )
        pantalla.blit(inst, (SCREEN_WIDTH // 2 - inst.get_width() // 2, 350))
