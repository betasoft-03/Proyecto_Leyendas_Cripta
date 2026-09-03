import os
import sqlite3
import pygame

# Inicialización de módulos de Pygame
pygame.init()
pygame.font.init()

# Configuración global de la ventana y rendimiento
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Leyendas de la Cripta")
clock = pygame.time.Clock()

# Paleta y fuentes del sistema
COLOR_FONDO_DEFECTO = (20, 20, 24)
COLOR_TEXTO = (240, 240, 245)
COLOR_RESALTE = (230, 180, 50)
COLOR_EXITO = (60, 210, 120)
COLOR_PELIGRO = (230, 60, 60)

FUENTE_TITULO = pygame.font.SysFont("consolas", 36, bold=True)
FUENTE_HUD = pygame.font.SysFont("consolas", 18, bold=True)
FUENTE_INFO = pygame.font.SysFont("consolas", 15)


def resolver_ruta(ruta_relativa: str) -> str:
    """Resuelve la ruta relativa tanto si se ejecuta desde la raíz como desde un subdirectorio."""
    base = os.path.dirname(os.path.abspath(__file__))
    # Si estamos dentro de la carpeta 'main.py', subimos un nivel para encontrar 'assets' y 'data'
    if not os.path.exists(os.path.join(base, "assets")):
        base = os.path.dirname(base)
    return os.path.join(base, ruta_relativa)


# ==============================================================================
# CLASES DE ENTIDADES (Mantenimiento de jerarquía y hitboxes de Pygame)
# ==============================================================================

class Personaje:
    """Clase base para personajes con posición y velocidad."""
    def __init__(self, x: float, y: float, velocidad: float):
        self.x = x
        self.y = y
        self.velocidad = velocidad


class Jugador(Personaje):
    """Jugador controlado por el usuario. Contiene imagen para renderizar y rect para colisiones."""
    def __init__(self, x: float, y: float, velocidad: float, imagen_path: str):
        super().__init__(x, y, velocidad)
        self.imagen_path = imagen_path
        self.imagen = self._cargar_imagen(imagen_path)
        # Rect usado para colisiones y renderizado (topleft corresponde a x, y)
        self.rect = self.imagen.get_rect(topleft=(int(x), int(y)))

    def _cargar_imagen(self, ruta: str) -> pygame.Surface:
        """Carga y escala la textura a 128x128 con respaldo procedimental en caso de error."""
        ruta_resuelta = resolver_ruta(ruta)
        try:
            if os.path.exists(ruta_resuelta):
                img = pygame.image.load(ruta_resuelta).convert_alpha()
                return pygame.transform.scale(img, (128, 128))
        except Exception as e:
            print(f"[Aviso] No se pudo cargar textura de jugador '{ruta}': {e}")

        # Superficie de respaldo si no existe el asset gráfico
        superficie = pygame.Surface((128, 128), pygame.SRCALPHA)
        pygame.draw.rect(superficie, (40, 130, 220), (0, 0, 128, 128), border_radius=12)
        pygame.draw.circle(superficie, (255, 255, 255), (64, 45), 22)
        pygame.draw.rect(superficie, (255, 255, 255), (44, 75, 40, 45), border_radius=6)
        return superficie

    def actualizar_posicion(self, nueva_x: float, nueva_y: float):
        """Actualiza las coordenadas reales y sincroniza la hitbox rect de Pygame."""
        self.x = nueva_x
        self.y = nueva_y
        self.rect.topleft = (int(self.x), int(self.y))


class Enemigo(Personaje):
    """Enemigo con hitbox invisible para colisiones y soporte de patrullaje vertical autónomo."""
    def __init__(
        self,
        x: float,
        y: float,
        velocidad: float = 0.0,
        imagen_path: str = "assets/enemigo.png",
        min_y: float = 50.0,
        max_y: float = 422.0
    ):
        super().__init__(x, y, velocidad)
        # Hitbox invisible definida con tamaño 128x128
        self.hitbox = pygame.Rect(int(x), int(y), 128, 128)
        self.direccion = 1  # 1: descendente, -1: ascendente
        self.min_y = min_y
        self.max_y = max_y
        self.imagen = self._cargar_imagen(imagen_path)

    def _cargar_imagen(self, ruta: str) -> pygame.Surface | None:
        """Carga y escala la textura a 128x128 píxeles si el asset está presente."""
        ruta_resuelta = resolver_ruta(ruta)
        try:
            if os.path.exists(ruta_resuelta):
                img = pygame.image.load(ruta_resuelta).convert_alpha()
                return pygame.transform.scale(img, (128, 128))
        except Exception as e:
            print(f"[Aviso] No se pudo cargar textura de enemigo '{ruta}': {e}")
        return None

    def actualizar_patrullaje(self):
        """Ejecuta el patrullaje vertical autónomo y sincroniza la hitbox de Pygame."""
        if self.velocidad > 0:
            self.y += self.velocidad * self.direccion

            # Rebote en los límites superior e inferior de patrullaje
            if self.y >= self.max_y:
                self.y = self.max_y
                self.direccion = -1
            elif self.y <= self.min_y:
                self.y = self.min_y
                self.direccion = 1

        # Sincronización estricta de la hitbox con las coordenadas del enemigo
        self.hitbox.topleft = (int(self.x), int(self.y))

    def dibujar(self, superficie: pygame.Surface, depurar_hitbox: bool = False):
        """Dibuja la imagen del enemigo y opcionalmente su hitbox para diagnóstico."""
        if self.imagen:
            superficie.blit(self.imagen, (self.x, self.y))
        else:
            # Renderizado por defecto si la textura no está disponible
            pygame.draw.rect(superficie, (180, 45, 45), self.hitbox, border_radius=10)

        if depurar_hitbox:
            pygame.draw.rect(superficie, (255, 30, 30), self.hitbox, 2)


# ==============================================================================
# PERSISTENCIA LOCAL SQLITE
# ==============================================================================

def init_db(db_path: str) -> sqlite3.Connection:
    """Inicializa la carpeta `data/` y la base de datos SQLite con soporte de nivel."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS jugador (
            id INTEGER PRIMARY KEY,
            x REAL,
            y REAL,
            nivel INTEGER DEFAULT 1
        )
        """
    )
    # Migración automática si la tabla ya existía sin la columna 'nivel'
    cur.execute("PRAGMA table_info(jugador)")
    columnas = [col[1] for col in cur.fetchall()]
    if "nivel" not in columnas:
        cur.execute("ALTER TABLE jugador ADD COLUMN nivel INTEGER DEFAULT 1")
    conn.commit()
    return conn


def guardar_posicion(conn: sqlite3.Connection, jugador: Jugador, nivel: int = 1):
    """Guarda la posición del jugador y el nivel actual en la tabla `jugador`."""
    cur = conn.cursor()
    cur.execute(
        "INSERT OR REPLACE INTO jugador (id, x, y, nivel) VALUES (1, ?, ?, ?)",
        (float(jugador.x), float(jugador.y), int(nivel)),
    )
    conn.commit()
    print(f"[BD] Partida guardada -> Nivel {nivel} en ({jugador.x:.1f}, {jugador.y:.1f})")


def cargar_partida(conn: sqlite3.Connection):
    """Carga la posición y nivel guardados si existen; devuelve (x, y, nivel) o None."""
    cur = conn.cursor()
    cur.execute("SELECT x, y, nivel FROM jugador WHERE id = 1")
    row = cur.fetchone()
    if row:
        nivel = int(row[2]) if len(row) > 2 and row[2] is not None else 1
        return (float(row[0]), float(row[1]), nivel)
    return None


# ==============================================================================
# ENTRADA DE TECLADO
# ==============================================================================

def manejar_entrada_teclas(jugador: Jugador):
    """Actualiza las coordenadas del jugador según las teclas presionadas (Flechas o WASD)."""
    keys = pygame.key.get_pressed()

    # Movimiento horizontal
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        jugador.x -= jugador.velocidad
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        jugador.x += jugador.velocidad

    # Movimiento vertical
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        jugador.y -= jugador.velocidad
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        jugador.y += jugador.velocidad

    # Delimitar dentro de los límites verticales visibles
    jugador.y = max(0, min(jugador.y, SCREEN_HEIGHT - 128))


# ==============================================================================
# SISTEMA DE ESCENAS Y NIVELES (State Pattern)
# ==============================================================================

class Escena:
    """Clase base para los estados y escenas del juego."""
    def __init__(self, gestor):
        self.gestor = gestor

    def manejar_evento(self, event: pygame.event.Event):
        pass

    def actualizar(self):
        pass

    def dibujar(self, pantalla: pygame.Surface):
        pass


class EscenaNivelBase(Escena):
    """Clase base común para los niveles del juego con colisiones, HUD y persistencia."""
    def __init__(self, gestor, nivel_id: int, fondo_path: str, color_fallback: tuple):
        super().__init__(gestor)
        self.nivel_id = nivel_id
        self.textura_fondo = self._cargar_fondo(fondo_path, color_fallback)
        self.enemigos: list[Enemigo] = []
        self.depurar_hitboxes = False
        self.frames_mensaje_guardado = 0

    def _cargar_fondo(self, ruta: str, color_fallback: tuple) -> pygame.Surface:
        """Carga y adapta la textura de fondo o genera un fondo plano con atmósfera de cripta."""
        ruta_resuelta = resolver_ruta(ruta)
        try:
            if os.path.exists(ruta_resuelta):
                img = pygame.image.load(ruta_resuelta).convert()
                return pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except Exception as e:
            print(f"[Aviso] No se pudo cargar fondo '{ruta}': {e}")

        # Fondo de respaldo estilizado
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        surf.fill(color_fallback)
        return surf

    def manejar_evento(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_g:
                # Guardado bajo demanda en la base de datos SQLite
                guardar_posicion(self.gestor.conn, self.gestor.jugador, self.nivel_id)
                self.frames_mensaje_guardado = 90  # Mostrar feedback durante 1.5 segundos
            elif event.key == pygame.K_h:
                # Alternar visualización de hitboxes para depuración
                self.depurar_hitboxes = not self.depurar_hitboxes

    def actualizar(self):
        jugador = self.gestor.jugador

        # Actualizar movimiento del jugador
        manejar_entrada_teclas(jugador)

        # Sincronizar el rect del jugador con sus coordenadas
        jugador.rect.topleft = (int(jugador.x), int(jugador.y))

        # Actualizar enemigos y comprobar colisiones (Hitbox de Pygame)
        for enemigo in self.enemigos:
            enemigo.actualizar_patrullaje()
            if jugador.rect.colliderect(enemigo.hitbox):
                print(f"[Colisión] Héroe interceptado por enemigo en Nivel {self.nivel_id}. Derrota.")
                self.gestor.cambiar_escena(EscenaGameOver(self.gestor, self.nivel_id))
                return

        if self.frames_mensaje_guardado > 0:
            self.frames_mensaje_guardado -= 1

    def dibujar(self, pantalla: pygame.Surface):
        # Renderizado de fondo
        pantalla.blit(self.textura_fondo, (0, 0))

        # Renderizado de enemigos
        for enemigo in self.enemigos:
            enemigo.dibujar(pantalla, self.depurar_hitboxes)

        # Renderizado del jugador
        pantalla.blit(self.gestor.jugador.imagen, (self.gestor.jugador.x, self.gestor.jugador.y))

        if self.depurar_hitboxes:
            pygame.draw.rect(pantalla, (0, 255, 0), self.gestor.jugador.rect, 2)

        # HUD superior
        txt_nivel = FUENTE_HUD.render(f"Nivel {self.nivel_id} - Leyendas de la Cripta", True, COLOR_TEXTO)
        pantalla.blit(txt_nivel, (20, 15))

        txt_controles = FUENTE_INFO.render(
            "[G] Guardar Partida  |  [H] Ver Hitboxes  |  Objetivo: Cruzar a la derecha (X > 750)",
            True,
            (180, 180, 195)
        )
        pantalla.blit(txt_controles, (20, 42))

        # Indicador visual de persistencia exitosa
        if self.frames_mensaje_guardado > 0:
            txt_guardado = FUENTE_HUD.render("✓ Partida guardada en SQLite (data/partidas.db)", True, COLOR_EXITO)
            pantalla.blit(txt_guardado, (20, SCREEN_HEIGHT - 35))


class Nivel1(EscenaNivelBase):
    """Nivel 1: Entrada a la cripta. Al superar x > 750 se avanza al Nivel 2."""
    def __init__(self, gestor):
        super().__init__(
            gestor=gestor,
            nivel_id=1,
            fondo_path="assets/fondo_nivel1.png",
            color_fallback=(22, 24, 28)
        )
        # Enemigo estático/guardián inicial como en la versión base
        self.enemigos = [
            Enemigo(600, 236, velocidad=0.0, imagen_path="assets/enemigo.png")
        ]
        pygame.display.set_caption("Leyendas de la Cripta - Nivel 1: Entrada a la Cripta")

    def actualizar(self):
        super().actualizar()

        # Condición de transición: Al superar x > 750, cambiar al Nivel 2
        if self.gestor.jugador.x > 750:
            print("[Nivel 1] ¡Portal alcanzado! (x > 750). Transicionando a Nivel 2...")
            # Reposicionar al héroe en x = 50
            self.gestor.jugador.actualizar_posicion(50, self.gestor.jugador.y)
            # Cambiar a la escena del Nivel 2
            self.gestor.cambiar_escena(Nivel2(self.gestor))


class Nivel2(EscenaNivelBase):
    """Nivel 2: Criptas Profundas. Con nueva textura de fondo y enemigo en patrullaje vertical."""
    def __init__(self, gestor):
        super().__init__(
            gestor=gestor,
            nivel_id=2,
            fondo_path="assets/fondo_nivel2.png",
            color_fallback=(32, 14, 20)
        )
        # Enemigo con movimiento vertical autónomo (patrullaje continuo)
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
            print("[Nivel 2] ¡Cripta conquistada! (x > 750). Victoria.")
            self.gestor.cambiar_escena(EscenaVictoria(self.gestor))


class EscenaGameOver(Escena):
    """Pantalla tras colisión con un enemigo."""
    def __init__(self, gestor, nivel_origen: int):
        super().__init__(gestor)
        self.nivel_origen = nivel_origen

    def manejar_evento(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                # Reiniciar el nivel actual reposicionando al jugador
                if self.nivel_origen == 1:
                    self.gestor.jugador.actualizar_posicion(50, 300)
                    self.gestor.cambiar_escena(Nivel1(self.gestor))
                else:
                    self.gestor.jugador.actualizar_posicion(50, 300)
                    self.gestor.cambiar_escena(Nivel2(self.gestor))
            elif event.key == pygame.K_ESCAPE:
                self.gestor.running = False

    def dibujar(self, pantalla: pygame.Surface):
        pantalla.fill((15, 8, 10))

        tit = FUENTE_TITULO.render("¡HAS CAÍDO EN LA CRIPTA!", True, COLOR_PELIGRO)
        pantalla.blit(tit, (SCREEN_WIDTH // 2 - tit.get_width() // 2, 200))

        sub = FUENTE_HUD.render(f"Fuiste interceptado por el guardián en el Nivel {self.nivel_origen}", True, COLOR_TEXTO)
        pantalla.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 270))

        inst = FUENTE_INFO.render("Presiona [R] para reintentar el nivel  |  [ESC] para salir", True, COLOR_RESALTE)
        pantalla.blit(inst, (SCREEN_WIDTH // 2 - inst.get_width() // 2, 350))


class EscenaVictoria(Escena):
    """Pantalla al completar el Nivel 2."""
    def __init__(self, gestor):
        super().__init__(gestor)

    def manejar_evento(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                # Reiniciar la aventura desde el Nivel 1
                self.gestor.jugador.actualizar_posicion(50, 300)
                self.gestor.cambiar_escena(Nivel1(self.gestor))
            elif event.key == pygame.K_ESCAPE:
                self.gestor.running = False

    def dibujar(self, pantalla: pygame.Surface):
        pantalla.fill((10, 20, 16))

        tit = FUENTE_TITULO.render("¡LEYENDAS DE LA CRIPTA SUPERADO!", True, COLOR_EXITO)
        pantalla.blit(tit, (SCREEN_WIDTH // 2 - tit.get_width() // 2, 200))

        sub = FUENTE_HUD.render("Has escapado con vida de las profundidades de la cripta.", True, COLOR_TEXTO)
        pantalla.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 270))

        inst = FUENTE_INFO.render("Presiona [R] para jugar de nuevo  |  [ESC] para salir", True, COLOR_RESALTE)
        pantalla.blit(inst, (SCREEN_WIDTH // 2 - inst.get_width() // 2, 350))


# ==============================================================================
# GESTOR DEL JUEGO Y BUCLE PRINCIPAL
# ==============================================================================

class GestorJuego:
    """Controlador central del ciclo de vida del juego, base de datos y transiciones de escena."""
    def __init__(self):
        self.running = True
        self.screen = screen
        self.clock = clock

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
            print("[BD] No hay partida previa guardada. Iniciando Nivel 1 desde posición inicial.")

        # Creación del jugador (velocidad 5, escala 128x128)
        self.jugador = Jugador(start_x, start_y, 5, "assets/heroe.png")

        # Configurar la escena inicial acorde a la base de datos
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

            # Lógica y actualización del estado activo
            self.escena_actual.actualizar()

            # Renderizado
            self.escena_actual.dibujar(self.screen)

            pygame.display.flip()
            self.clock.tick(FPS)

        # Cierre seguro de recursos al finalizar
        self.conn.close()
        pygame.quit()


def main():
    gestor = GestorJuego()
    gestor.ejecutar()


if __name__ == "__main__":
    main()