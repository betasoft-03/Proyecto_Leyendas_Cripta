from typing import Any, List, Tuple
import pygame

from src.config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FUENTE_TITULO,
    FUENTE_INFO,
    COLOR_RESALTE,
)
from src.interfaz import BotonUI
from src.scenes.base import EscenaBase


class EscenaMenu(EscenaBase):
    """
    Pantalla de menú principal de Leyendas de la Cripta.
    Al presionar ENTER (pygame.K_RETURN) transiciona al estado "NIVEL_1".
    """

    TEXTO_TITULO = "LEYENDAS DE LA CRIPTA"
    def __init__(self, gestor: Any) -> None:
        super().__init__(gestor)
        self.posicion_inicial: Tuple[float, float] = (50.0, 300.0)
        self.nivel_guardado: int = 1
        self.boton_entrar = BotonUI(SCREEN_WIDTH // 2 - 150, 312, 300, 44, "Entrar en la Cripta")
        self.boton_fisicas = BotonUI(SCREEN_WIDTH // 2 - 150, 368, 300, 44, "Práctica de combate")

    def al_entrar(self, **datos: Any) -> None:
        super().al_entrar(**datos)
        self.posicion_inicial = tuple(datos.get("posicion_inicial", (50.0, 300.0)))
        self.nivel_guardado = int(datos.get("nivel_guardado", 1))

        if pygame.display.get_surface() is not None:
            pygame.display.set_caption("Leyendas de la Cripta - Menú Principal")

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if self.boton_entrar.comprobar_clic(evento.pos, evento.button == 1):
                    self.entrar_nivel()
                    return
                if self.boton_fisicas.comprobar_clic(evento.pos, evento.button == 1):
                    self.gestor.cambiar_escena("NIVEL_1_FISICAS", **self.datos_entrada)
                    return
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.entrar_nivel()
                    return
                elif evento.key == pygame.K_F2:
                    self.gestor.cambiar_escena("NIVEL_1_FISICAS", **self.datos_entrada)
                    return
                elif evento.key == pygame.K_ESCAPE and hasattr(self.gestor, "running"):
                    self.gestor.running = False

    def entrar_nivel(self) -> None:
        posicion = self.posicion_inicial if self.nivel_guardado == 1 else (50.0, 300.0)
        self.gestor.cambiar_escena("NIVEL_1", posicion=posicion, puntaje=0, vida=100)

    def actualizar(self, dt: float) -> None:
        posicion = pygame.mouse.get_pos()
        self.boton_entrar.actualizar(posicion)
        self.boton_fisicas.actualizar(posicion)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        # Fondo oscuro atmosférico de la cripta
        pantalla.fill((14, 14, 22))

        # Marco decorativo sutil
        marco = pygame.Rect(40, 40, SCREEN_WIDTH - 80, SCREEN_HEIGHT - 80)
        pygame.draw.rect(pantalla, (55, 50, 72), marco, width=2, border_radius=12)

        # Título principal
        titulo = FUENTE_TITULO.render(self.TEXTO_TITULO, True, COLOR_RESALTE)
        pantalla.blit(titulo, (SCREEN_WIDTH // 2 - titulo.get_width() // 2, 165))

        # Línea separadora bajo el título
        pygame.draw.line(
            pantalla,
            (95, 78, 45),
            (SCREEN_WIDTH // 2 - 220, 220),
            (SCREEN_WIDTH // 2 + 220, 220),
            2,
        )

        # Subtítulo ambiental
        subtitulo = FUENTE_INFO.render(
            "RPG 2D de exploración y supervivencia en las profundidades",
            True,
            (180, 180, 198),
        )
        pantalla.blit(subtitulo, (SCREEN_WIDTH // 2 - subtitulo.get_width() // 2, 240))

        self.boton_entrar.dibujar(pantalla)
        self.boton_fisicas.dibujar(pantalla)

        # Controles de ayuda en la parte inferior
        ayuda = FUENTE_INFO.render(
            "Enter para entrar  |  F2 para practicar  |  Esc para salir",
            True,
            (140, 142, 160),
        )
        pantalla.blit(ayuda, (SCREEN_WIDTH // 2 - ayuda.get_width() // 2, SCREEN_HEIGHT - 95))
