"""
Módulo Backtesting - Motor de backtesting y análisis de performance

Contiene el motor de backtesting, métricas de evaluación
y herramientas de visualización de resultados.
"""

from .engine import BacktestEngine
from .metrics import PerformanceMetrics
from .visualizer import ResultsVisualizer

__all__ = ["BacktestEngine", "PerformanceMetrics", "ResultsVisualizer"]
