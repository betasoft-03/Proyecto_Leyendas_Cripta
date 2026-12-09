from abc import ABC, abstractmethod
from collections.abc import Sequence
from math import dist

import pygame


class ComponenteSalud:
    """Controla los puntos de vida y la invulnerabilidad temporal al recibir daño."""

    def __init__(self, vida_maxima: int, duracion_invulnerable: float = 1.0) -> None:
        self.vida_maxima = vida_maxima
        self.vida = vida_maxima
        self.duracion_invulnerable = duracion_invulnerable
        self.temporizador_invulnerable = 0.0

    def esta_vivo(self) -> bool:
        return self.vida > 0

    def actualizar(self, dt: float) -> None:
        restante = self.temporizador_invulnerable - dt
        self.temporizador_invulnerable = restante if restante > 1e-9 else 0.0

    def recibir_dano(self, cantidad: int) -> bool:
        if cantidad <= 0 or not self.esta_vivo() or self.temporizador_invulnerable > 0:
            return False
        self.vida = max(0, self.vida - cantidad)
        self.temporizador_invulnerable = self.duracion_invulnerable
        return True


class CajaAtaque:
    """Golpe de duración limitada que afecta una vez a cada objetivo alcanzado."""

    def __init__(self, dano: int, duracion: float = 0.20, recarga: float = 0.45) -> None:
        self.dano = dano
        self.duracion = duracion
        self.recarga = recarga
        self.activo_restante = 0.0
        self.recarga_restante = 0.0
        self.objetivos: set[ComponenteSalud] = set()

    def iniciar(self) -> bool:
        if self.recarga_restante > 0:
            return False
        self.activo_restante = self.duracion
        self.recarga_restante = self.recarga
        self.objetivos.clear()
        return True

    def actualizar(self, dt: float) -> None:
        self.activo_restante = max(0.0, self.activo_restante - dt)
        self.recarga_restante = max(0.0, self.recarga_restante - dt)

    def rectangulo(self, cuerpo: pygame.Rect, direccion: int) -> pygame.Rect | None:
        if self.activo_restante <= 0:
            return None
        alcance = 45
        x = cuerpo.right if direccion > 0 else cuerpo.left - alcance
        return pygame.Rect(x, cuerpo.centery - 16, alcance, 32)

    def impactar(
        self,
        caja: pygame.Rect | None,
        hurtbox: pygame.Rect,
        salud: ComponenteSalud,
    ) -> bool:
        if caja is None or salud in self.objetivos or not caja.colliderect(hurtbox):
            return False
        self.objetivos.add(salud)
        return salud.recibir_dano(self.dano)


class EntidadBase(ABC):
    """Entidad con posición subpíxel, velocidad y una caja de colisión."""

    def __init__(self, x: float, y: float, ancho: int, alto: int) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.hitbox = pygame.Rect(round(x), round(y), ancho, alto)

    @abstractmethod
    def actualizar(self, dt: float, solidos: Sequence[pygame.Rect]) -> None:
        """Actualiza la entidad con el tiempo transcurrido en segundos."""

    def mover_con_colisiones(self, dt: float, solidos: Sequence[pygame.Rect]) -> None:
        ancho, alto = self.hitbox.size
        destino_x = self.x + self.vx * dt
        choque_x = False
        for muro in solidos:
            if self.y >= muro.bottom or self.y + alto <= muro.top:
                continue
            if self.vx > 0 and self.x + ancho <= muro.left <= destino_x + ancho:
                destino_x = muro.left - ancho
                choque_x = True
            elif self.vx < 0 and destino_x <= muro.right <= self.x:
                destino_x = muro.right
                choque_x = True
        if choque_x:
            self.vx = 0.0
        self.x = destino_x

        destino_y = self.y + self.vy * dt
        choque_y = False
        for muro in solidos:
            if self.x >= muro.right or self.x + ancho <= muro.left:
                continue
            if self.vy > 0 and self.y + alto <= muro.top <= destino_y + alto:
                destino_y = muro.top - alto
                choque_y = True
            elif self.vy < 0 and destino_y <= muro.bottom <= self.y:
                destino_y = muro.bottom
                choque_y = True
        if choque_y:
            self.vy = 0.0
        self.y = destino_y

        self.hitbox.topleft = (round(self.x), round(self.y))


class JugadorFisico(EntidadBase):
    VELOCIDAD = 200.0
    GRAVEDAD = 960.0
    TAMANO = (56, 56)

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, *self.TAMANO)
        self.salud = ComponenteSalud(100)
        self.hurtbox = self.hitbox.copy()
        self.attackbox: pygame.Rect | None = None
        self.ataque = CajaAtaque(25)
        self.direccion = 1

    def actualizar(self, dt: float, solidos: Sequence[pygame.Rect]) -> None:
        self.salud.actualizar(dt)
        teclas = pygame.key.get_pressed()
        izquierda = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
        derecha = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]
        direccion_nueva = derecha - izquierda
        if direccion_nueva:
            self.direccion = direccion_nueva
        self.vx = direccion_nueva * self.VELOCIDAD
        self.vy += self.GRAVEDAD * dt
        self.mover_con_colisiones(dt, solidos)
        self.hurtbox.center = self.hitbox.center
        self.attackbox = self.ataque.rectangulo(self.hitbox, self.direccion)


class EnemigoFisico(EntidadBase):
    TAMANO = (52, 52)
    RANGO_VISION = 300.0
    RANGO_ATAQUE = 50.0
    VELOCIDAD_PATRULLA = 65.0
    VELOCIDAD_PERSECUCION = 145.0

    def __init__(self, x: float, y: float, jugador: JugadorFisico) -> None:
        super().__init__(x, y, *self.TAMANO)
        self.jugador = jugador
        self.salud = ComponenteSalud(50)
        self.hurtbox = self.hitbox.copy()
        self.attackbox: pygame.Rect | None = None
        self.ataque = CajaAtaque(25, recarga=2.0)
        self.direccion = 1
        self.direccion_patrulla = 1
        self.limites_patrulla = (x - 90, x + 50)
        self.estado = "PATRULLA"
        self.comportamientos = {
            "PATRULLA": self.patrullar,
            "PERSECUCION": self.perseguir,
            "ATAQUE": self.atacar,
        }

    @property
    def cooldown_ataque(self) -> float:
        return self.ataque.recarga_restante

    def actualizar(self, dt: float, solidos: Sequence[pygame.Rect]) -> None:
        self.salud.actualizar(dt)
        self.ataque.actualizar(dt)
        self.attackbox = None
        if not self.salud.esta_vivo():
            return

        distancia = dist(self.hitbox.center, self.jugador.hitbox.center)
        self.comportamientos[self.estado](distancia)
        self.vy += JugadorFisico.GRAVEDAD * dt
        self.mover_con_colisiones(dt, solidos)
        self.hurtbox.center = self.hitbox.center
        self.attackbox = self.ataque.rectangulo(self.hitbox, self.direccion)

    def patrullar(self, distancia: float) -> None:
        if distancia <= self.RANGO_VISION:
            self.estado = "PERSECUCION"
            return
        izquierda, derecha = self.limites_patrulla
        if self.x <= izquierda:
            self.direccion_patrulla = 1
        elif self.x >= derecha:
            self.direccion_patrulla = -1
        self.direccion = self.direccion_patrulla
        self.vx = self.direccion * self.VELOCIDAD_PATRULLA

    def perseguir(self, distancia: float) -> None:
        if distancia > self.RANGO_VISION:
            self.vx = 0.0
            self.estado = "PATRULLA"
            return
        if distancia <= self.RANGO_ATAQUE:
            self.vx = 0.0
            if self.cooldown_ataque <= 0.0:
                self.estado = "ATAQUE"
            return
        diferencia_x = self.jugador.hitbox.centerx - self.hitbox.centerx
        if diferencia_x != 0:
            self.direccion = 1 if diferencia_x > 0 else -1
        self.vx = self.direccion * self.VELOCIDAD_PERSECUCION if diferencia_x else 0.0

    def atacar(self, distancia: float) -> None:
        if distancia > self.RANGO_ATAQUE:
            self.estado = "PERSECUCION"
            return
        diferencia_x = self.jugador.hitbox.centerx - self.hitbox.centerx
        if diferencia_x != 0:
            self.direccion = 1 if diferencia_x > 0 else -1
        self.ataque.iniciar()
        self.estado = "PERSECUCION"
