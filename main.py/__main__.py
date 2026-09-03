import os
import sys

# Permitir la ejecución directa como módulo o directorio mediante `python main.py`
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import main

if __name__ == "__main__":
    main()
