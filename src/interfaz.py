import pygame

from src.config import COLOR_TEXTO, FUENTE_HUD, FUENTE_INFO


class GestorUI:
    def dibujar_barra_salud(
        self,
        pantalla: pygame.Surface,
        rect: pygame.Rect,
        vida: int,
        maxima: int,
        nombre: str,
        color: tuple[int, int, int],
    ) -> None:
        interior = rect.inflate(-4, -4)
        ancho = round(interior.width * max(0, min(vida, maxima)) / maxima)
        pygame.draw.rect(pantalla, (57, 58, 73), rect, border_radius=5)
        pygame.draw.rect(pantalla, (26, 27, 36), interior)
        if ancho:
            pygame.draw.rect(pantalla, color, (interior.x, interior.y, ancho, interior.height))
        texto = FUENTE_INFO.render(f"{nombre}  {vida}/{maxima}", True, COLOR_TEXTO)
        pantalla.blit(texto, (rect.x, rect.y - texto.get_height() - 4))


class BotonUI:
    def __init__(self, x: int, y: int, ancho: int, alto: int, texto: str) -> None:
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.texto = FUENTE_HUD.render(texto, True, COLOR_TEXTO)
        self.bajo_puntero = False

    def comprobar_clic(self, posicion_mouse: tuple[int, int], clic_izquierdo: bool) -> bool:
        return clic_izquierdo and self.rect.collidepoint(posicion_mouse)

    def actualizar(self, posicion_mouse: tuple[int, int]) -> None:
        self.bajo_puntero = self.rect.collidepoint(posicion_mouse)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        fondo = (99, 76, 45) if self.bajo_puntero else (66, 50, 30)
        pygame.draw.rect(pantalla, fondo, self.rect, border_radius=8)
        pygame.draw.rect(pantalla, (171, 134, 76), self.rect, width=1, border_radius=8)
        pantalla.blit(self.texto, self.texto.get_rect(center=self.rect.center))
