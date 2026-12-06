import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Tuple
import pygame

from src.config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    resolver_ruta,
    FUENTE_HUD,
    FUENTE_INFO,
    COLOR_TEXTO,
    COLOR_EXITO,
    COLOR_RESALTE,
)
from src.database import guardar_posicion
from src.entities.enemigo import Enemigo


class EscenaBase(ABC):
    """
    Contrato abstracto para todas las escenas/estados de la Máquina de Estados.

    Cada escena concreta es responsable únicamente de su propia entrada, lógica
    y renderizado, eliminando condicionales if/else del bucle principal.
    """

    def __init__(self, gestor: Any) -> None:
        self.gestor = gestor
        self.datos_entrada: Dict[str, Any] = {}

    def al_entrar(self, **datos: Any) -> None:
        """
        Hook del ciclo de vida invocado al activar la escena.
        Recibe los datos transferidos desde la escena anterior (ej. puntaje, vida).
        """
        self.datos_entrada = dict(datos)

    def al_salir(self) -> None:
        """Hook del ciclo de vida invocado justo antes de abandonar la escena."""
        pass

    @abstractmethod
    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        """Procesa la lista de eventos de Pygame ocurridos en el frame actual."""
        raise NotImplementedError

    @abstractmethod
    def actualizar(self, dt: float) -> None:
        """Actualiza la lógica de la escena usando el delta time (en segundos)."""
        raise NotImplementedError

    @abstractmethod
    def dibujar(self, pantalla: pygame.Surface) -> None:
        """Renderiza el estado visual de la escena sobre la superficie principal."""
        raise NotImplementedError


class EscenaNivelBase(EscenaBase):
    """Clase base para niveles jugables con HUD, colisiones y persistencia SQLite."""

    def __init__(
        self,
        gestor: Any,
        nivel_id: int,
        nombre_escena: str,
        titulo_ventana: str,
        fondo_path: str,
        color_fallback: Tuple[int, int, int],
    ) -> None:
        super().__init__(gestor)
        self.nivel_id = nivel_id
        self.nombre_escena = nombre_escena
        self.titulo_ventana = titulo_ventana
        self.textura_fondo = self._cargar_fondo(fondo_path, color_fallback)
        self.enemigos: List[Enemigo] = []
        self.depurar_hitboxes: bool = False
        self.tiempo_mensaje_guardado: float = 0.0
        self.puntaje: int = 0
        self.vida: int = 100

    def _cargar_fondo(self, ruta: str, color_fallback: Tuple[int, int, int]) -> pygame.Surface:
        """Carga y adapta la textura de fondo o genera un fondo plano de respaldo."""
        ruta_resuelta = resolver_ruta(ruta)
        try:
            if os.path.exists(ruta_resuelta):
                img = pygame.image.load(ruta_resuelta)
                if pygame.display.get_surface() is not None:
                    img = img.convert()
                return pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except Exception as e:
            print(f"[Aviso] No se pudo cargar fondo '{ruta}': {e}")

        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        surf.fill(color_fallback)
        return surf

    def _crear_enemigos(self) -> List[Enemigo]:
        """Devuelve la configuración inicial de enemigos del nivel."""
        return []

    def al_entrar(self, **datos: Any) -> None:
        """Inicializa o reinicia el nivel aplicando los datos recibidos por transición."""
        super().al_entrar(**datos)
        self.puntaje = int(datos.get("puntaje", self.puntaje))
        self.vida = int(datos.get("vida", self.vida))
        self.tiempo_mensaje_guardado = 0.0
        self.enemigos = self._crear_enemigos()

        posicion = datos.get("posicion")
        if posicion is not None and hasattr(self.gestor, "jugador"):
            self.gestor.jugador.actualizar_posicion(posicion[0], posicion[1])

        if pygame.display.get_surface() is not None:
            pygame.display.set_caption(self.titulo_ventana)

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_g:
                    # Persistencia bajo demanda con la tecla G
                    guardar_posicion(self.gestor.conn, self.gestor.jugador, self.nivel_id)
                    self.tiempo_mensaje_guardado = 1.5  # Mostrar feedback por 1.5 segundos
                elif evento.key == pygame.K_h:
                    # Alternar renderizado de hitboxes
                    self.depurar_hitboxes = not self.depurar_hitboxes

    def actualizar(self, dt: float) -> None:
        jugador = self.gestor.jugador

        # Actualizar movimiento del jugador basado en Delta Time
        jugador.manejar_entrada_teclas(dt)

        # Actualizar patrullaje de enemigos basado en Delta Time y comprobar colisiones
        for enemigo in self.enemigos:
            enemigo.actualizar_patrullaje(dt)
            if jugador.rect.colliderect(enemigo.hitbox):
                print(f"[Colisión] Interceptado en Nivel {self.nivel_id}. Derrota.")
                self.gestor.cambiar_escena(
                    "GAME_OVER",
                    nivel_origen=self.nivel_id,
                    escena_origen=self.nombre_escena,
                    puntaje=self.puntaje,
                    vida=0,
                )
                return

        if self.tiempo_mensaje_guardado > 0.0:
            self.tiempo_mensaje_guardado = max(0.0, self.tiempo_mensaje_guardado - dt)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        # 1. Textura de fondo
        pantalla.blit(self.textura_fondo, (0, 0))

        # 2. Enemigos
        for enemigo in self.enemigos:
            enemigo.dibujar(pantalla, self.depurar_hitboxes)

        # 3. Jugador
        pantalla.blit(
            self.gestor.jugador.imagen,
            (int(round(self.gestor.jugador.x)), int(round(self.gestor.jugador.y))),
        )

        if self.depurar_hitboxes:
            pygame.draw.rect(pantalla, (0, 255, 0), self.gestor.jugador.rect, 2)

        # 4. HUD
        txt_nivel = FUENTE_HUD.render(f"Nivel {self.nivel_id} - Leyendas de la Cripta", True, COLOR_TEXTO)
        pantalla.blit(txt_nivel, (20, 15))

        txt_estado = FUENTE_HUD.render(f"Vida: {self.vida}  |  Puntaje: {self.puntaje}", True, COLOR_RESALTE)
        pantalla.blit(txt_estado, (SCREEN_WIDTH - txt_estado.get_width() - 20, 15))

        txt_controles = FUENTE_INFO.render(
            "[G] Guardar  |  [H] Ver Hitboxes  |  Objetivo: Cruzar a la derecha (X > 750)",
            True,
            (180, 180, 195),
        )
        pantalla.blit(txt_controles, (20, 42))

        # Indicador de guardado SQLite
        if self.tiempo_mensaje_guardado > 0.0:
            txt_guardado = FUENTE_HUD.render("✓ Partida guardada en SQLite (data/partidas.db)", True, COLOR_EXITO)
            pantalla.blit(txt_guardado, (20, SCREEN_HEIGHT - 35))
