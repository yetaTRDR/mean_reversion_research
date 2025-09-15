"""
Módulo Strategies - Implementaciones de estrategias de trading

Contiene las diferentes estrategias de trading implementadas,
todas basadas en la clase abstracta BaseStrategy.
"""

from .mean_reversion import MeanReversionStrategy

__all__ = ["MeanReversionStrategy"]
