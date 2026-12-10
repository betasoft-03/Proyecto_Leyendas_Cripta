import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import pygame

from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, resolver_ruta
from src.database import init_db, cargar_partida
from src.entities.jugador import Jugador
from src.scenes.base import EscenaBase
from src.scenes.fisicas import EscenaNivel1Fisicas
from src.scenes.menu import EscenaMenu
from src.scenes.levels import EscenaNivel1, EscenaNivel2
from src.scenes.screens import EscenaGameOver, EscenaVictoria


@dataclass
class Fundido:
    destino: str
    datos: Dict[str, Any]
    tiempo: float = 0.0


class GestorEscenas:
    """
    Máquina de Estados Finitos (Scene Manager) encargada exclusivamente del registro,
    transición y delegación polimórfica entre escenas del videojuego.
    """

    DURACION_FUNDIDO = 0.45

    def __init__(self, escenas: Optional[Dict[str, EscenaBase]] = None) -> None:
        self.escenas: Dict[str, EscenaBase] = {}
        self.escena_actual: Optional[EscenaBase] = None
        self.nombre_escena_actual: Optional[str] = None
        self.ultimo_contexto: Dict[str, Any] = {}
        self.tiempo_hitstop = 0.0
        self.fundido: Optional[Fundido] = None
        self.opacidad_fundido = 0
        self.capa_fundido = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.capa_fundido.fill((0, 0, 0))

        if escenas:
            for nombre, escena in escenas.items():
                self.registrar_escena(nombre, escena)

    def registrar_escena(self, nombre: str, escena: EscenaBase) -> None:
        """Registra una instancia de EscenaBase bajo una clave única en el diccionario de estados."""
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("El nombre de la escena debe ser una cadena de texto no vacía.")
        if not isinstance(escena, EscenaBase):
            raise TypeError(
                f"La escena '{nombre}' debe heredar de EscenaBase, se recibió {type(escena).__name__}."
            )
        self.escenas[nombre] = escena

    def cambiar_escena(self, nombre_escena: str, **kwargs: Any) -> None:
        """
        Efectúa la transición al estado indicado transfiriendo datos arbitrarios
        (como puntaje, vida, posición o nivel de origen) mediante **kwargs.
        """
        if nombre_escena not in self.escenas:
            disponibles = ", ".join(sorted(self.escenas.keys())) or "(ninguna)"
            raise KeyError(
                f"La escena '{nombre_escena}' no está registrada. Escenas disponibles: {disponibles}"
            )

        if self.escena_actual is not None:
            self.escena_actual.al_salir()

        self.escena_actual = self.escenas[nombre_escena]
        self.nombre_escena_actual = nombre_escena
        self.ultimo_contexto = dict(kwargs)
        self.tiempo_hitstop = 0.0
        self.fundido = None
        self.opacidad_fundido = 0
        self.escena_actual.al_entrar(**kwargs)

    def iniciar_fundido(self, destino: str, **datos: Any) -> None:
        self.fundido = Fundido(destino, datos)

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        """Delega el manejo de eventos a la escena activa."""
        if self.escena_actual is not None and self.fundido is None:
            self.escena_actual.manejar_eventos(eventos)

    def actualizar(self, dt: float) -> None:
        """Delega la actualización lógica a la escena activa usando delta time."""
        if self.fundido is not None:
            fundido = self.fundido
            fundido.tiempo += dt
            fraccion = min(1.0, fundido.tiempo / self.DURACION_FUNDIDO)
            if fraccion == 1.0:
                self.cambiar_escena(fundido.destino, **fundido.datos)
            self.opacidad_fundido = round(255 * fraccion)
            return
        self.opacidad_fundido = 0
        if self.tiempo_hitstop > 0:
            self.tiempo_hitstop = max(0.0, self.tiempo_hitstop - dt)
            return
        if self.escena_actual is not None:
            self.escena_actual.actualizar(dt)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        """Delega el renderizado a la escena activa."""
        if self.escena_actual is not None:
            self.escena_actual.dibujar(pantalla)
        if self.opacidad_fundido > 0:
            self.capa_fundido.set_alpha(self.opacidad_fundido)
            pantalla.blit(self.capa_fundido, (0, 0))


class GestorJuego:
    """
    Orquestador del ciclo de vida del motor: ventana, reloj, persistencia SQLite,
    entidades globales y bucle principal sin condicionales if/else por escena.
    """

    MAPA_ESCENAS_NIVEL: Dict[int, str] = {
        1: "NIVEL_1",
        2: "NIVEL_2",
    }

    def __init__(self) -> None:
        self.running: bool = True
        self.screen: pygame.Surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.reloj: pygame.time.Clock = pygame.time.Clock()
        self.clock: pygame.time.Clock = self.reloj

        # Inicialización de la base de datos local SQLite (usa variables cargadas desde .env)
        db_path = resolver_ruta(os.path.join("data", "partidas.db"))
        self.conn = init_db(db_path)

        # Cargar partida guardada o usar valores predeterminados
        partida = cargar_partida(self.conn)
        if partida:
            start_x, start_y, nivel_guardado = partida
            print(f"[BD] Partida reanudada: Nivel {nivel_guardado} en ({start_x}, {start_y})")
        else:
            start_x, start_y, nivel_guardado = 50, 300, 1
            print("[BD] No hay partida previa guardada. Iniciando Nivel 1.")

        # Creación del jugador (velocidad 200 px/s, escala 128x128)
        self.jugador = Jugador(start_x, start_y, 200.0, "assets/heroe.png")

        # Máquina de estados desacoplada por composición (Principio de Responsabilidad Única)
        self.gestor_escenas = GestorEscenas(
            {
                "MENU": EscenaMenu(self),
                "NIVEL_1": EscenaNivel1(self),
                "NIVEL_1_FISICAS": EscenaNivel1Fisicas(self),
                "NIVEL_2": EscenaNivel2(self),
                "GAME_OVER": EscenaGameOver(self),
                "VICTORIA": EscenaVictoria(self),
            }
        )

        # Estado inicial: Menú Principal (al pulsar ENTER transiciona a "NIVEL_1")
        self.gestor_escenas.cambiar_escena(
            "MENU",
            posicion_inicial=(start_x, start_y),
            nivel_guardado=nivel_guardado,
        )

    @property
    def escena_actual(self) -> Optional[EscenaBase]:
        """Expone de solo lectura la escena actualmente activa en el gestor de escenas."""
        return self.gestor_escenas.escena_actual

    def cambiar_escena(self, nombre_escena: str, **kwargs: Any) -> None:
        """Fachada para solicitar transiciones de escena con paso de datos (**kwargs)."""
        self.gestor_escenas.cambiar_escena(nombre_escena, **kwargs)

    def ejecutar(self) -> None:
        """Bucle principal de ejecución del videojuego con física basada en Delta Time."""
        while self.running:
            # Delta Time en segundos para física independiente de la tasa de fotogramas
            dt = self.reloj.tick(60) / 1000.0
            eventos = pygame.event.get()

            for evento in eventos:
                if evento.type == pygame.QUIT:
                    self.running = False

            if not self.running:
                break

            # Delegación polimórfica directa a la Máquina de Estados
            self.gestor_escenas.manejar_eventos(eventos)
            self.gestor_escenas.actualizar(dt)
            self.gestor_escenas.dibujar(self.screen)

            pygame.display.flip()

        # Cierre seguro de recursos al finalizar
        self.conn.close()
        pygame.quit()
