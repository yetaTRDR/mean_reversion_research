"""
Indicadores de Medias Móviles

Implementación de diferentes tipos de medias móviles siguiendo principios de POO:
- Clase base abstracta para todas las medias móviles
- Implementaciones específicas para SMA, EMA, WMA
- Patrón Strategy para diferentes algoritmos de cálculo
"""

from abc import ABC, abstractmethod
import pandas as pd
import numpy as np
from typing import Union, Optional


class MovingAverageBase(ABC):
    """
    Clase base abstracta para todas las medias móviles
    
    Demuestra:
    - Abstracción: Define interfaz común
    - Template Method: Flujo común de cálculo
    """
    
    def __init__(self, window: int):
        """
        Constructor base
        
        Args:
            window: Ventana de cálculo
        """
        if window <= 0:
            raise ValueError("La ventana debe ser mayor que 0")
        
        self._window = window
        self._name = self.__class__.__name__
    
    @property
    def window(self) -> int:
        """Ventana de cálculo"""
        return self._window
    
    @property
    def name(self) -> str:
        """Nombre del indicador"""
        return f"{self._name}({self._window})"
    
    @abstractmethod
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular la media móvil (método abstracto)
        
        Args:
            data: Serie de datos
            
        Returns:
            Serie con la media móvil calculada
        """
        pass
    
    def __call__(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Permitir usar la instancia como función
        
        Args:
            data: Serie de datos
            
        Returns:
            Media móvil calculada
        """
        return self.calculate(data)
    
    def __str__(self) -> str:
        return self.name
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(window={self._window})"


class SimpleMovingAverage(MovingAverageBase):
    """
    Media Móvil Simple (SMA)
    
    Calcula el promedio aritmético de los últimos N valores.
    """
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular SMA
        
        Args:
            data: Serie de precios
            
        Returns:
            Serie con SMA
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        return data.rolling(window=self._window, min_periods=1).mean()


class ExponentialMovingAverage(MovingAverageBase):
    """
    Media Móvil Exponencial (EMA)
    
    Da más peso a los valores más recientes usando un factor de suavizado.
    """
    
    def __init__(self, window: int, alpha: Optional[float] = None):
        """
        Constructor para EMA
        
        Args:
            window: Ventana de cálculo
            alpha: Factor de suavizado (opcional, se calcula automáticamente)
        """
        super().__init__(window)
        
        # Calcular alpha si no se proporciona
        self._alpha = alpha if alpha is not None else 2.0 / (window + 1)
        
        if not 0 < self._alpha <= 1:
            raise ValueError("Alpha debe estar entre 0 y 1")
    
    @property
    def alpha(self) -> float:
        """Factor de suavizado"""
        return self._alpha
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular EMA
        
        Args:
            data: Serie de precios
            
        Returns:
            Serie con EMA
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        return data.ewm(alpha=self._alpha, adjust=False).mean()


class WeightedMovingAverage(MovingAverageBase):
    """
    Media Móvil Ponderada (WMA)
    
    Asigna pesos linealmente decrecientes a los valores más antiguos.
    """
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular WMA
        
        Args:
            data: Serie de precios
            
        Returns:
            Serie con WMA
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        # Crear pesos lineales
        weights = np.arange(1, self._window + 1)
        
        def wma_calc(x):
            if len(x) < self._window:
                # Si no hay suficientes datos, usar los disponibles
                w = weights[:len(x)]
                return np.average(x, weights=w)
            else:
                return np.average(x, weights=weights)
        
        return data.rolling(window=self._window, min_periods=1).apply(wma_calc, raw=True)


class AdaptiveMovingAverage(MovingAverageBase):
    """
    Media Móvil Adaptativa
    
    Ajusta dinámicamente la ventana basada en la volatilidad del mercado.
    """
    
    def __init__(self, window: int, volatility_window: int = 20):
        """
        Constructor para AMA
        
        Args:
            window: Ventana base de cálculo
            volatility_window: Ventana para calcular volatilidad
        """
        super().__init__(window)
        self._volatility_window = volatility_window
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular AMA
        
        Args:
            data: Serie de precios
            
        Returns:
            Serie con AMA
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        # Calcular volatilidad (desviación estándar móvil)
        volatility = data.rolling(window=self._volatility_window).std()
        
        # Normalizar volatilidad para ajustar la ventana
        vol_normalized = volatility / volatility.rolling(window=50).mean()
        
        # Ajustar ventana basada en volatilidad
        # Alta volatilidad -> ventana más corta (más reactiva)
        # Baja volatilidad -> ventana más larga (más suave)
        adaptive_window = self._window / (1 + vol_normalized.fillna(1))
        adaptive_window = adaptive_window.clip(lower=2, upper=self._window * 2)
        
        # Calcular media móvil adaptativa
        result = pd.Series(index=data.index, dtype=float)
        
        for i in range(len(data)):
            if i == 0:
                result.iloc[i] = data.iloc[i]
            else:
                window = int(adaptive_window.iloc[i])
                start_idx = max(0, i - window + 1)
                result.iloc[i] = data.iloc[start_idx:i+1].mean()
        
        return result


class MovingAverageFactory:
    """
    Factory para crear diferentes tipos de medias móviles
    
    Demuestra el patrón Factory Method
    """
    
    _ma_types = {
        'SMA': SimpleMovingAverage,
        'EMA': ExponentialMovingAverage,
        'WMA': WeightedMovingAverage,
        'AMA': AdaptiveMovingAverage
    }
    
    @classmethod
    def create(cls, ma_type: str, window: int, **kwargs) -> MovingAverageBase:
        """
        Crear una media móvil del tipo especificado
        
        Args:
            ma_type: Tipo de media móvil ('SMA', 'EMA', 'WMA', 'AMA')
            window: Ventana de cálculo
            **kwargs: Argumentos adicionales específicos del tipo
            
        Returns:
            Instancia de la media móvil
            
        Raises:
            ValueError: Si el tipo no es soportado
        """
        ma_type = ma_type.upper()
        
        if ma_type not in cls._ma_types:
            available = ', '.join(cls._ma_types.keys())
            raise ValueError(f"Tipo '{ma_type}' no soportado. Disponibles: {available}")
        
        ma_class = cls._ma_types[ma_type]
        return ma_class(window, **kwargs)
    
    @classmethod
    def get_available_types(cls) -> list:
        """
        Obtener tipos de medias móviles disponibles
        
        Returns:
            Lista de tipos disponibles
        """
        return list(cls._ma_types.keys())


# Funciones de conveniencia para compatibilidad con código existente
def sma(data: Union[pd.Series, np.ndarray], window: int) -> pd.Series:
    """
    Función de conveniencia para SMA
    
    Args:
        data: Serie de datos
        window: Ventana de cálculo
        
    Returns:
        SMA calculada
    """
    return SimpleMovingAverage(window).calculate(data)


def ema(data: Union[pd.Series, np.ndarray], window: int, alpha: Optional[float] = None) -> pd.Series:
    """
    Función de conveniencia para EMA
    
    Args:
        data: Serie de datos
        window: Ventana de cálculo
        alpha: Factor de suavizado opcional
        
    Returns:
        EMA calculada
    """
    return ExponentialMovingAverage(window, alpha).calculate(data)


def wma(data: Union[pd.Series, np.ndarray], window: int) -> pd.Series:
    """
    Función de conveniencia para WMA
    
    Args:
        data: Serie de datos
        window: Ventana de cálculo
        
    Returns:
        WMA calculada
    """
    return WeightedMovingAverage(window).calculate(data)
