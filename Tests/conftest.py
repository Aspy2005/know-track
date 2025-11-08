import sys
import os

# Obtiene la ruta de la carpeta raíz del proyecto (la que contiene KnowTrackCore)
# '..' sube un nivel desde la carpeta 'Tests'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))