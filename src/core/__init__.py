"""
Módulo Core - Clases base y abstracciones fundamentales

Contiene las interfaces y clases abstractas que definen
la arquitectura base del sistema de trading.
"""

from .base_strategy import BaseStrategy, Signal
from .data_manager import DataManager
from .portfolio import Portfolio, Position, PositionType, PortfolioObserver

__all__ = [
    "BaseStrategy", 
    "Signal",
    "DataManager", 
    "Portfolio", 
    "Position", 
    "PositionType", 
    "PortfolioObserver"
]
