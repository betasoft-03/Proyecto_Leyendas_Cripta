#!/usr/bin/env python3
"""Punto de entrada principal para el videojuego Leyendas de la Cripta."""
import sys
import os

# Asegurar que el directorio raíz del proyecto esté en el path de módulos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database import cargar_env
from src.engine import GestorJuego


def main():
    # Carga de variables de entorno de forma segura al iniciar la aplicación
    cargar_env()
    gestor = GestorJuego()
    gestor.ejecutar()


if __name__ == "__main__":
    main()
