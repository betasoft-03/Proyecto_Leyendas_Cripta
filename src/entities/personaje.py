class Personaje:
    """Clase base para personajes con posición y velocidad."""
    def __init__(self, x: float, y: float, velocidad: float):
        self.x = x
        self.y = y
        self.velocidad = velocidad
