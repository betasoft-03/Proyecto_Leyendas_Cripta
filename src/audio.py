from array import array
from io import BytesIO
from math import exp, sin, tau
from pathlib import Path
from random import Random
from sys import byteorder
from typing import Iterable
import wave

import pygame


FRECUENCIA = 22050


def onda_wav(muestras: Iterable[float]) -> BytesIO:
    datos = array("h", (round(max(-1.0, min(1.0, muestra)) * 32767) for muestra in muestras))
    if byteorder == "big":
        datos.byteswap()
    salida = BytesIO()
    with wave.open(salida, "wb") as archivo:
        archivo.setparams((1, 2, FRECUENCIA, 0, "NONE", "not compressed"))
        archivo.writeframes(datos.tobytes())
    salida.seek(0)
    return salida


def explosion_wav() -> BytesIO:
    ruido = Random(28)
    return onda_wav(
        (0.7 * (ruido.random() * 2 - 1) + 0.3 * sin(tau * (86 * t - 52 * t**2)))
        * min(1.0, 140 * t) * exp(-12 * t)
        for i in range(FRECUENCIA // 2)
        for t in (i / FRECUENCIA,)
    )


def ambiente_wav() -> BytesIO:
    return onda_wav(
        (0.65 + 0.25 * sin(tau * t / 4))
        * (0.17 * sin(tau * 55 * t) + 0.06 * sin(tau * 82.5 * t))
        for i in range(4 * FRECUENCIA)
        for t in (i / FRECUENCIA,)
    )


class GestorAudio:
    def __init__(self) -> None:
        self.efectos: dict[str, pygame.mixer.Sound] = {}

    def reproducir_musica(self, ruta_archivo: str) -> None:
        if pygame.mixer.get_init() is None:
            return
        if Path(ruta_archivo).is_file():
            pygame.mixer.music.load(ruta_archivo)
        else:
            pygame.mixer.music.load(ambiente_wav(), "wav")
        pygame.mixer.music.set_volume(0.32)
        pygame.mixer.music.play(-1)

    def detener_musica(self) -> None:
        if pygame.mixer.get_init() is not None:
            pygame.mixer.music.stop()

    def reproducir_efecto(self, ruta_archivo: str) -> None:
        if pygame.mixer.get_init() is None:
            return
        if ruta_archivo not in self.efectos:
            fuente = ruta_archivo if Path(ruta_archivo).is_file() else explosion_wav()
            efecto = pygame.mixer.Sound(file=fuente)
            efecto.set_volume(0.55)
            self.efectos[ruta_archivo] = efecto
        self.efectos[ruta_archivo].play()
