import os
import pygame
from typing import List
from src.config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    resolver_ruta,
    FUENTE_HUD,
    FUENTE_INFO,
    COLOR_TEXTO,
    COLOR_EXITO,
)
from src.database import guardar_posicion
from src.entities.enemigo import Enemigo


class Escena:
    """Interfaz base para las escenas y estados del juego."""
    def __init__(self, gestor):
        self.gestor = gestor

    def manejar_evento(self, event: pygame.event.Event):
        pass

    def actualizar(self):
        pass

    def dibujar(self, pantalla: pygame.Surface):
        pass


class EscenaNivelBase(Escena):
    """Clase base para niveles de la cripta con HUD, colisiones y persistencia SQLite."""
    def __init__(self, gestor, nivel_id: int, fondo_path: str, color_fallback: tuple):
        super().__init__(gestor)
        self.nivel_id = nivel_id
        self.textura_fondo = self._cargar_fondo(fondo_path, color_fallback)
        self.enemigos: List[Enemigo] = []
        self.depurar_hitboxes = False
        self.frames_mensaje_guardado = 0

    def _cargar_fondo(self, ruta: str, color_fallback: tuple) -> pygame.Surface:
        """Carga y adapta la textura de fondo o genera un fondo plano de respaldo."""
        ruta_resuelta = resolver_ruta(ruta)
        try:
            if os.path.exists(ruta_resuelta):
                img = pygame.image.load(ruta_resuelta).convert()
                return pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except Exception as e:
            print(f"[Aviso] No se pudo cargar fondo '{ruta}': {e}")

        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        surf.fill(color_fallback)
        return surf

    def manejar_evento(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_g:
                # Persistencia bajo demanda con la tecla G
                guardar_posicion(self.gestor.conn, self.gestor.jugador, self.nivel_id)
                self.frames_mensaje_guardado = 90  # Mostrar feedback por 1.5 segundos
            elif event.key == pygame.K_h:
                # Alternar renderizado de hitboxes
                self.depurar_hitboxes = not self.depurar_hitboxes

    def actualizar(self):
        jugador = self.gestor.jugador

        # Actualizar movimiento del jugador
        jugador.manejar_entrada_teclas()

        # Actualizar patrullaje de enemigos y comprobar colisiones por hitbox
        for enemigo in self.enemigos:
            enemigo.actualizar_patrullaje()
            if jugador.rect.colliderect(enemigo.hitbox):
                print(f"[Colisión] Interceptado en Nivel {self.nivel_id}. Derrota.")
                from src.scenes.screens import EscenaGameOver
                self.gestor.cambiar_escena(EscenaGameOver(self.gestor, self.nivel_id))
                return

        if self.frames_mensaje_guardado > 0:
            self.frames_mensaje_guardado -= 1

    def dibujar(self, pantalla: pygame.Surface):
        # 1. Textura de fondo
        pantalla.blit(self.textura_fondo, (0, 0))

        # 2. Enemigos
        for enemigo in self.enemigos:
            enemigo.dibujar(pantalla, self.depurar_hitboxes)

        # 3. Jugador
        pantalla.blit(self.gestor.jugador.imagen, (self.gestor.jugador.x, self.gestor.jugador.y))

        if self.depurar_hitboxes:
            pygame.draw.rect(pantalla, (0, 255, 0), self.gestor.jugador.rect, 2)

        # 4. HUD
        txt_nivel = FUENTE_HUD.render(f"Nivel {self.nivel_id} - Leyendas de la Cripta", True, COLOR_TEXTO)
        pantalla.blit(txt_nivel, (20, 15))

        txt_controles = FUENTE_INFO.render(
            "[G] Guardar  |  [H] Ver Hitboxes  |  Objetivo: Cruzar a la derecha (X > 750)",
            True,
            (180, 180, 195)
        )
        pantalla.blit(txt_controles, (20, 42))

        # Indicador de guardado SQLite
        if self.frames_mensaje_guardado > 0:
            txt_guardado = FUENTE_HUD.render("✓ Partida guardada en SQLite (data/partidas.db)", True, COLOR_EXITO)
            pantalla.blit(txt_guardado, (20, SCREEN_HEIGHT - 35))
