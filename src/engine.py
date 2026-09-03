import os
import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, resolver_ruta
from src.database import init_db, cargar_partida
from src.entities.jugador import Jugador
from src.scenes.base import Escena
from src.scenes.levels import Nivel1, Nivel2


class GestorJuego:
    """Controlador central del ciclo de vida del juego, base de datos y transiciones de escena."""
    def __init__(self):
        self.running = True
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

        # Inicialización de la base de datos local SQLite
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

        # Creación del jugador (velocidad 5, escala 128x128)
        self.jugador = Jugador(start_x, start_y, 5, "assets/heroe.png")

        # Configurar la escena inicial acorde al progreso guardado
        self.escena_actual: Escena = Nivel2(self) if nivel_guardado == 2 else Nivel1(self)

    def cambiar_escena(self, nueva_escena: Escena):
        """Efectúa la transición a una nueva escena."""
        self.escena_actual = nueva_escena

    def ejecutar(self):
        """Bucle principal de ejecución del videojuego a 60 FPS."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.escena_actual.manejar_evento(event)

            # Lógica y actualización de la escena activa
            self.escena_actual.actualizar()

            # Renderizado
            self.escena_actual.dibujar(self.screen)

            pygame.display.flip()
            self.clock.tick(FPS)

        # Cierre seguro de recursos al finalizar
        self.conn.close()
        pygame.quit()
