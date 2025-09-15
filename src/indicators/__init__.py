"""
Módulo Indicators - Indicadores técnicos y estadísticos

Contiene implementaciones de indicadores técnicos organizados
por categorías: medias móviles, momentum, estadísticos, etc.
"""

from .moving_averages import (
    SimpleMovingAverage, 
    ExponentialMovingAverage, 
    WeightedMovingAverage,
    AdaptiveMovingAverage,
    MovingAverageFactory,
    sma, ema, wma
)
from .statistical import (
    ZScore, 
    BollingerBands, 
    PercentileRank,
    NormalizedDistance,
    RollingStatistics,
    zscore, bollinger_bands, percentile_rank
)
from .momentum import (
    RSI, 
    ROC, 
    Stochastic, 
    MACD,
    rsi, roc, stochastic, macd
)

__all__ = [
    # Moving Averages
    "SimpleMovingAverage",
    "ExponentialMovingAverage", 
    "WeightedMovingAverage",
    "AdaptiveMovingAverage",
    "MovingAverageFactory",
    "sma", "ema", "wma",
    
    # Statistical
    "ZScore",
    "BollingerBands",
    "PercentileRank",
    "NormalizedDistance", 
    "RollingStatistics",
    "zscore", "bollinger_bands", "percentile_rank",
    
    # Momentum
    "RSI",
    "ROC",
    "Stochastic",
    "MACD",
    "rsi", "roc", "stochastic", "macd"
]
