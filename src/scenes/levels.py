from typing import Any, List
from src.config import SCREEN_HEIGHT
from src.entities.enemigo import Enemigo
from src.scenes.base import EscenaNivelBase


class EscenaNivel1(EscenaNivelBase):
    """
    Escena jugable del Nivel 1: Entrada a la Cripta.
    Integra al héroe, los enemigos, el entorno de la cripta y la transición al Nivel 2.
    """

    def __init__(self, gestor: Any) -> None:
        super().__init__(
            gestor=gestor,
            nivel_id=1,
            nombre_escena="NIVEL_1",
            titulo_ventana="Leyendas de la Cripta - Nivel 1: Entrada a la Cripta",
            fondo_path="assets/fondo_nivel1.png",
            color_fallback=(22, 24, 28),
        )

    def _crear_enemigos(self) -> List[Enemigo]:
        return [
            Enemigo(600, 236, velocidad=0.0, imagen_path="assets/enemigo.png")
        ]

    def actualizar(self, dt: float) -> None:
        super().actualizar(dt)
        if self.gestor.escena_actual is not self:
            return

        # Condición de transición: al superar x > 750, avanzar al Nivel 2 transfiriendo datos
        if self.gestor.jugador.x > 750:
            print("[Nivel 1] ¡Portal alcanzado! (x > 750). Avanzando al Nivel 2...")
            self.gestor.cambiar_escena(
                "NIVEL_2",
                posicion=(50, self.gestor.jugador.y),
                puntaje=self.puntaje + 100,
                vida=self.vida,
            )


class EscenaNivel2(EscenaNivelBase):
    """
    Escena jugable del Nivel 2: Criptas Profundas.
    Incluye nueva textura de entorno y enemigo con patrullaje vertical autónomo.
    """

    def __init__(self, gestor: Any) -> None:
        super().__init__(
            gestor=gestor,
            nivel_id=2,
            nombre_escena="NIVEL_2",
            titulo_ventana="Leyendas de la Cripta - Nivel 2: Criptas Profundas",
            fondo_path="assets/fondo_nivel2.png",
            color_fallback=(32, 14, 20),
        )

    def _crear_enemigos(self) -> List[Enemigo]:
        return [
            Enemigo(
                x=520,
                y=100,
                velocidad=150.0,
                imagen_path="assets/enemigo.png",
                min_y=40.0,
                max_y=SCREEN_HEIGHT - 128 - 40.0,
            )
        ]

    def actualizar(self, dt: float) -> None:
        super().actualizar(dt)
        if self.gestor.escena_actual is not self:
            return

        # Condición de victoria final en Nivel 2 transfiriendo estado final
        if self.gestor.jugador.x > 750:
            print("[Nivel 2] ¡Cripta superada! (x > 750). Victoria.")
            self.gestor.cambiar_escena(
                "VICTORIA",
                puntaje=self.puntaje + 250,
                vida=self.vida,
            )


# Alias de compatibilidad con versiones previas
Nivel1 = EscenaNivel1
Nivel2 = EscenaNivel2
