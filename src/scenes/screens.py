from typing import Any, List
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
from src.scenes.base import EscenaBase


class EscenaGameOver(EscenaBase):
    """Pantalla tras colisión con un enemigo."""

    def __init__(self, gestor: Any) -> None:
        super().__init__(gestor)
        self.nivel_origen: int = 1
        self.escena_origen: str = "NIVEL_1"
        self.puntaje: int = 0
        self.vida: int = 0

    def al_entrar(self, **datos: Any) -> None:
        super().al_entrar(**datos)
        self.nivel_origen = int(datos.get("nivel_origen", 1))
        self.escena_origen = str(datos.get("escena_origen", f"NIVEL_{self.nivel_origen}"))
        self.puntaje = int(datos.get("puntaje", 0))
        self.vida = int(datos.get("vida", 0))

        if pygame.display.get_surface() is not None:
            pygame.display.set_caption("Leyendas de la Cripta - Derrota")

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_r:
                    self.gestor.cambiar_escena(
                        self.escena_origen,
                        posicion=(50, 300),
                        puntaje=0,
                        vida=100,
                    )
                elif evento.key == pygame.K_m:
                    self.gestor.cambiar_escena("MENU")
                elif evento.key == pygame.K_ESCAPE:
                    self.gestor.running = False

    def actualizar(self, dt: float) -> None:
        pass

    def dibujar(self, pantalla: pygame.Surface) -> None:
        pantalla.fill((15, 8, 10))

        tit = FUENTE_TITULO.render("¡HAS CAÍDO EN LA CRIPTA!", True, COLOR_PELIGRO)
        pantalla.blit(tit, (SCREEN_WIDTH // 2 - tit.get_width() // 2, 185))

        sub = FUENTE_HUD.render(
            f"Fuiste interceptado por el guardián en el Nivel {self.nivel_origen}",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 255))

        stats = FUENTE_HUD.render(
            f"Puntaje alcanzado: {self.puntaje}  |  Vida: {self.vida}",
            True,
            COLOR_RESALTE,
        )
        pantalla.blit(stats, (SCREEN_WIDTH // 2 - stats.get_width() // 2, 295))

        inst = FUENTE_INFO.render(
            "[R] Reintentar nivel  |  [M] Menú principal  |  [ESC] Salir",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(inst, (SCREEN_WIDTH // 2 - inst.get_width() // 2, 360))


class EscenaVictoria(EscenaBase):
    """Pantalla al completar el Nivel 2 de la cripta."""

    def __init__(self, gestor: Any) -> None:
        super().__init__(gestor)
        self.puntaje: int = 0
        self.vida: int = 100

    def al_entrar(self, **datos: Any) -> None:
        super().al_entrar(**datos)
        self.puntaje = int(datos.get("puntaje", 0))
        self.vida = int(datos.get("vida", 100))

        if pygame.display.get_surface() is not None:
            pygame.display.set_caption("Leyendas de la Cripta - ¡Victoria!")

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_r:
                    self.gestor.cambiar_escena(
                        "NIVEL_1",
                        posicion=(50, 300),
                        puntaje=0,
                        vida=100,
                    )
                elif evento.key == pygame.K_m:
                    self.gestor.cambiar_escena("MENU")
                elif evento.key == pygame.K_ESCAPE:
                    self.gestor.running = False

    def actualizar(self, dt: float) -> None:
        pass

    def dibujar(self, pantalla: pygame.Surface) -> None:
        pantalla.fill((10, 20, 16))

        tit = FUENTE_TITULO.render("¡LEYENDAS DE LA CRIPTA SUPERADO!", True, COLOR_EXITO)
        pantalla.blit(tit, (SCREEN_WIDTH // 2 - tit.get_width() // 2, 185))

        sub = FUENTE_HUD.render(
            "Has escapado con vida de las profundidades de la cripta.",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 255))

        stats = FUENTE_HUD.render(
            f"Puntaje final: {self.puntaje}  |  Vida restante: {self.vida}",
            True,
            COLOR_RESALTE,
        )
        pantalla.blit(stats, (SCREEN_WIDTH // 2 - stats.get_width() // 2, 295))

        inst = FUENTE_INFO.render(
            "[R] Jugar de nuevo  |  [M] Menú principal  |  [ESC] Salir",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(inst, (SCREEN_WIDTH // 2 - inst.get_width() // 2, 360))
