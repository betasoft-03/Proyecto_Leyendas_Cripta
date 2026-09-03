import pygame
from src.config import SCREEN_HEIGHT
from src.entities.enemigo import Enemigo
from src.scenes.base import EscenaNivelBase
from src.scenes.screens import EscenaVictoria


class Nivel1(EscenaNivelBase):
    """Nivel 1: Entrada a la cripta. Al superar x > 750 se avanza al Nivel 2."""
    def __init__(self, gestor):
        super().__init__(
            gestor=gestor,
            nivel_id=1,
            fondo_path="assets/fondo_nivel1.png",
            color_fallback=(22, 24, 28)
        )
        self.enemigos = [
            Enemigo(600, 236, velocidad=0.0, imagen_path="assets/enemigo.png")
        ]
        pygame.display.set_caption("Leyendas de la Cripta - Nivel 1: Entrada a la Cripta")

    def actualizar(self):
        super().actualizar()

        # Condición de transición: al superar x > 750, cambiar al Nivel 2
        if self.gestor.jugador.x > 750:
            print("[Nivel 1] ¡Portal alcanzado! (x > 750). Avanzando al Nivel 2...")
            # Reposicionar al héroe en x = 50
            self.gestor.jugador.actualizar_posicion(50, self.gestor.jugador.y)
            # Cambiar de escena a Nivel 2
            self.gestor.cambiar_escena(Nivel2(self.gestor))


class Nivel2(EscenaNivelBase):
    """Nivel 2: Criptas Profundas. Nueva textura y enemigo con patrullaje vertical autónomo."""
    def __init__(self, gestor):
        super().__init__(
            gestor=gestor,
            nivel_id=2,
            fondo_path="assets/fondo_nivel2.png",
            color_fallback=(32, 14, 20)
        )
        # Enemigo con movimiento vertical autónomo continuo
        self.enemigos = [
            Enemigo(
                x=520,
                y=100,
                velocidad=3.5,
                imagen_path="assets/enemigo.png",
                min_y=40.0,
                max_y=SCREEN_HEIGHT - 128 - 40.0
            )
        ]
        pygame.display.set_caption("Leyendas de la Cripta - Nivel 2: Criptas Profundas")

    def actualizar(self):
        super().actualizar()

        # Condición de victoria final en Nivel 2
        if self.gestor.jugador.x > 750:
            print("[Nivel 2] ¡Cripta superada! (x > 750). Victoria.")
            self.gestor.cambiar_escena(EscenaVictoria(self.gestor))
