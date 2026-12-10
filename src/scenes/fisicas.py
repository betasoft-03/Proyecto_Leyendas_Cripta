from typing import Any, List

import pygame

from src.audio import GestorAudio
from src.config import (
    COLOR_RESALTE,
    COLOR_TEXTO,
    FUENTE_HUD,
    FUENTE_INFO,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    resolver_ruta,
)
from src.entities.entidades import EnemigoFisico, JugadorFisico
from src.interfaz import GestorUI
from src.particulas import EmisorParticulas
from src.scenes.base import EscenaBase


class EscenaNivel1Fisicas(EscenaBase):
    """Variante lateral del nivel 1 con físicas y combate."""

    INICIO = (80.0, 120.0)

    def __init__(self, gestor: Any) -> None:
        super().__init__(gestor)
        self.sprite = pygame.transform.smoothscale(gestor.jugador.imagen, JugadorFisico.TAMANO)
        imagen_enemigo = pygame.image.load(resolver_ruta("assets/enemigo.png")).convert_alpha()
        self.sprite_enemigo = pygame.transform.smoothscale(imagen_enemigo, EnemigoFisico.TAMANO)
        suelo_y = SCREEN_HEIGHT - 60
        self.suelo = pygame.Rect(0, suelo_y, SCREEN_WIDTH, 60)
        self.muro = pygame.Rect(SCREEN_WIDTH // 2, suelo_y - 160, 48, 160)
        self.solidos = [
            self.suelo,
            self.muro,
            pygame.Rect(-1, 0, 1, SCREEN_HEIGHT),
            pygame.Rect(SCREEN_WIDTH, 0, 1, SCREEN_HEIGHT),
        ]
        self.interfaz = GestorUI()
        self.audio = GestorAudio()
        self.particulas = EmisorParticulas((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.reiniciar()

    def reiniciar(self) -> None:
        self.particulas.limpiar()
        self.jugador = JugadorFisico(*self.INICIO)
        self.enemigo = EnemigoFisico(
            285.0, self.suelo.top - EnemigoFisico.TAMANO[1], self.jugador
        )

    def al_entrar(self, **datos: Any) -> None:
        super().al_entrar(**datos)
        self.reiniciar()
        pygame.display.set_caption("Leyendas de la Cripta - Combate")
        self.audio.reproducir_musica(resolver_ruta("assets/ambiente.wav"))

    def al_salir(self) -> None:
        self.audio.detener_musica()

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type != pygame.KEYDOWN:
                continue
            if evento.key == pygame.K_ESCAPE:
                self.gestor.cambiar_escena("MENU", **self.datos_entrada)
                return
            if evento.key == pygame.K_r:
                self.reiniciar()
            if evento.key == pygame.K_SPACE:
                self.jugador.ataque.iniciar()

    def actualizar(self, dt: float) -> None:
        self.particulas.actualizar(dt)
        self.jugador.actualizar(dt, self.solidos)
        self.enemigo.actualizar(dt, self.solidos)
        impacto = self.jugador.ataque.impactar(
            self.jugador.attackbox, self.enemigo.hurtbox, self.enemigo.salud
        )
        gestor_escenas = self.gestor.gestor_escenas
        if impacto and not self.enemigo.salud.esta_vivo():
            self.audio.reproducir_efecto(resolver_ruta("assets/explosion.wav"))
            self.particulas.emitir(self.enemigo.hitbox.center, 15)
            gestor_escenas.tiempo_hitstop = 0.1
        if self.enemigo.salud.esta_vivo():
            self.enemigo.ataque.impactar(
                self.enemigo.attackbox, self.jugador.hurtbox, self.jugador.salud
            )
            if not self.jugador.salud.esta_vivo():
                gestor_escenas.iniciar_fundido(
                    "GAME_OVER", nivel_origen=1, escena_origen="NIVEL_1_FISICAS", vida=0
                )
        self.jugador.ataque.actualizar(dt)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        pantalla.fill((20, 22, 31))
        pygame.draw.rect(pantalla, (67, 70, 84), self.suelo)
        pygame.draw.rect(pantalla, (140, 107, 64), self.muro)
        pantalla.blit(self.sprite, self.jugador.hitbox)
        pygame.draw.rect(pantalla, COLOR_RESALTE, self.jugador.hitbox, width=1)
        if self.jugador.salud.temporizador_invulnerable > 0:
            pygame.draw.rect(pantalla, (255, 83, 78), self.jugador.hurtbox, width=3)
        if self.enemigo.salud.esta_vivo():
            pantalla.blit(self.sprite_enemigo, self.enemigo.hitbox)
            if self.enemigo.salud.temporizador_invulnerable > 0:
                pygame.draw.rect(pantalla, (255, 83, 78), self.enemigo.hurtbox, width=3)
        if self.jugador.attackbox is not None:
            pygame.draw.rect(pantalla, (105, 219, 242), self.jugador.attackbox, width=2)
        if self.enemigo.salud.esta_vivo() and self.enemigo.attackbox is not None:
            pygame.draw.rect(pantalla, (255, 113, 89), self.enemigo.attackbox, width=2)
        self.particulas.dibujar(pantalla)
        titulo = FUENTE_HUD.render("Leyendas de la Cripta — Combate", True, COLOR_RESALTE)
        controles = FUENTE_INFO.render(
            "A/D o flechas para mover  |  Espacio para atacar  |  R para reiniciar  |  ESC para volver",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(titulo, (24, 20))
        pantalla.blit(controles, (24, 48))
        self.interfaz.dibujar_barra_salud(
            pantalla, pygame.Rect(24, 96, 212, 16),
            self.jugador.salud.vida, self.jugador.salud.vida_maxima, "Jugador", (83, 205, 133),
        )
        self.interfaz.dibujar_barra_salud(
            pantalla, pygame.Rect(SCREEN_WIDTH - 236, 96, 212, 16),
            self.enemigo.salud.vida, self.enemigo.salud.vida_maxima, "Enemigo", (230, 105, 89),
        )
