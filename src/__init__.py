"""
Mean Reversion Trading Research Package

Un paquete educativo para aprender trading algorítmico con Python,
enfocado en estrategias de reversión a la media.
"""

__version__ = "1.0.0"
__author__ = "Mean Reversion Research Team"
__email__ = "contact@meanreversion.dev"

# Importaciones principales para facilitar el uso
from src.core.base_strategy import BaseStrategy
from src.strategies.mean_reversion import MeanReversionStrategy
from src.core.data_manager import DataManager

__all__ = [
    "BaseStrategy",
    "MeanReversionStrategy", 
    "DataManager"
]
