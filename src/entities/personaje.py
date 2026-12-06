class Personaje:
    """Clase base para personajes con posición flotante y velocidad en píxeles por segundo."""

    def __init__(self, x: float, y: float, velocidad: float) -> None:
        self.x: float = float(x)
        self.y: float = float(y)
        self.velocidad: float = float(velocidad)
