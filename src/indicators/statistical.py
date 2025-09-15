"""
Indicadores Estadísticos

Implementación de indicadores basados en estadística:
- Z-Score con ventana móvil
- Bandas de Bollinger
- Percentiles móviles
- Normalización de distancias
"""

import pandas as pd
import numpy as np
from typing import Union, Tuple, Optional
from abc import ABC, abstractmethod


class StatisticalIndicatorBase(ABC):
    """
    Clase base para indicadores estadísticos
    """
    
    def __init__(self, window: int):
        if window <= 0:
            raise ValueError("La ventana debe ser mayor que 0")
        
        self._window = window
        self._name = self.__class__.__name__
    
    @property
    def window(self) -> int:
        return self._window
    
    @property 
    def name(self) -> str:
        return f"{self._name}({self._window})"
    
    @abstractmethod
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        pass
    
    def __call__(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        return self.calculate(data)


class ZScore(StatisticalIndicatorBase):
    """
    Z-Score con ventana móvil
    
    Calcula cuántas desviaciones estándar está un valor
    de la media móvil.
    """
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular Z-Score móvil
        
        Args:
            data: Serie de datos
            
        Returns:
            Serie con Z-Scores
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        rolling_mean = data.rolling(window=self._window).mean()
        rolling_std = data.rolling(window=self._window).std()
        
        # Evitar división por cero
        rolling_std = rolling_std.replace(0, np.nan)
        
        z_score = (data - rolling_mean) / rolling_std
        
        return z_score


class BollingerBands(StatisticalIndicatorBase):
    """
    Bandas de Bollinger
    
    Calcula bandas superior e inferior basadas en 
    desviaciones estándar de la media móvil.
    """
    
    def __init__(self, window: int, std_dev: float = 2.0):
        """
        Constructor para Bandas de Bollinger
        
        Args:
            window: Ventana para la media móvil
            std_dev: Número de desviaciones estándar
        """
        super().__init__(window)
        self._std_dev = std_dev
    
    @property
    def std_dev(self) -> float:
        return self._std_dev
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.DataFrame:
        """
        Calcular Bandas de Bollinger
        
        Args:
            data: Serie de precios
            
        Returns:
            DataFrame con columnas: middle, upper, lower
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        # Media móvil (banda media)
        middle_band = data.rolling(window=self._window).mean()
        
        # Desviación estándar móvil
        rolling_std = data.rolling(window=self._window).std()
        
        # Bandas superior e inferior
        upper_band = middle_band + (rolling_std * self._std_dev)
        lower_band = middle_band - (rolling_std * self._std_dev)
        
        return pd.DataFrame({
            'middle': middle_band,
            'upper': upper_band,
            'lower': lower_band
        }, index=data.index)
    
    def calculate_position(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular posición del precio dentro de las bandas
        
        Args:
            data: Serie de precios
            
        Returns:
            Serie con valores entre 0 y 1:
            - 0: Precio en banda inferior
            - 0.5: Precio en banda media
            - 1: Precio en banda superior
        """
        bands = self.calculate(data)
        
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        # Calcular posición relativa
        band_width = bands['upper'] - bands['lower']
        position = (data - bands['lower']) / band_width
        
        # Limitar entre 0 y 1
        position = position.clip(0, 1)
        
        return position


class PercentileRank(StatisticalIndicatorBase):
    """
    Rango Percentil Móvil
    
    Calcula en qué percentil se encuentra el valor actual
    dentro de la ventana móvil.
    """
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular rango percentil móvil
        
        Args:
            data: Serie de datos
            
        Returns:
            Serie con percentiles (0-100)
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        def percentile_rank(x):
            if len(x) < 2:
                return 50.0  # Valor neutral
            
            current_value = x.iloc[-1]
            sorted_values = np.sort(x)
            
            # Calcular percentil
            rank = np.searchsorted(sorted_values, current_value, side='right')
            percentile = (rank / len(sorted_values)) * 100
            
            return percentile
        
        return data.rolling(window=self._window).apply(percentile_rank, raw=False)


class NormalizedDistance:
    """
    Distancia Normalizada entre dos series
    
    Calcula la distancia entre dos series y la normaliza
    usando estadísticas móviles.
    """
    
    def __init__(self, window: int):
        if window <= 0:
            raise ValueError("La ventana debe ser mayor que 0")
        
        self._window = window
    
    @property
    def window(self) -> int:
        return self._window
    
    def calculate_distance(self, series1: pd.Series, series2: pd.Series, 
                         method: str = "relative") -> pd.Series:
        """
        Calcular distancia entre dos series
        
        Args:
            series1: Primera serie
            series2: Segunda serie
            method: Método de cálculo ("relative", "absolute", "log")
            
        Returns:
            Serie con distancias
        """
        if method == "relative":
            # Distancia relativa: (s1 - s2) / s2
            distance = (series1 - series2) / series2
        elif method == "absolute":
            # Distancia absoluta: s1 - s2
            distance = series1 - series2
        elif method == "log":
            # Distancia logarítmica: log(s1/s2)
            distance = np.log(series1 / series2)
        else:
            raise ValueError("Método debe ser 'relative', 'absolute' o 'log'")
        
        return distance
    
    def normalize_distance(self, distance: pd.Series) -> pd.Series:
        """
        Normalizar distancia usando Z-Score móvil
        
        Args:
            distance: Serie de distancias
            
        Returns:
            Serie con distancias normalizadas
        """
        rolling_mean = distance.rolling(window=self._window).mean()
        rolling_std = distance.rolling(window=self._window).std()
        
        # Evitar división por cero
        rolling_std = rolling_std.replace(0, np.nan)
        
        normalized = (distance - rolling_mean) / rolling_std
        
        return normalized
    
    def calculate_normalized_distance(self, series1: pd.Series, series2: pd.Series,
                                    method: str = "relative") -> pd.Series:
        """
        Calcular y normalizar distancia en un solo paso
        
        Args:
            series1: Primera serie
            series2: Segunda serie
            method: Método de cálculo de distancia
            
        Returns:
            Serie con distancias normalizadas
        """
        distance = self.calculate_distance(series1, series2, method)
        return self.normalize_distance(distance)


class RollingStatistics:
    """
    Estadísticas móviles generales
    
    Clase utilitaria para calcular diferentes estadísticas
    con ventanas móviles.
    """
    
    def __init__(self, window: int):
        if window <= 0:
            raise ValueError("La ventana debe ser mayor que 0")
        
        self._window = window
    
    @property
    def window(self) -> int:
        return self._window
    
    def mean(self, data: pd.Series) -> pd.Series:
        """Media móvil"""
        return data.rolling(window=self._window).mean()
    
    def std(self, data: pd.Series) -> pd.Series:
        """Desviación estándar móvil"""
        return data.rolling(window=self._window).std()
    
    def var(self, data: pd.Series) -> pd.Series:
        """Varianza móvil"""
        return data.rolling(window=self._window).var()
    
    def min(self, data: pd.Series) -> pd.Series:
        """Mínimo móvil"""
        return data.rolling(window=self._window).min()
    
    def max(self, data: pd.Series) -> pd.Series:
        """Máximo móvil"""
        return data.rolling(window=self._window).max()
    
    def median(self, data: pd.Series) -> pd.Series:
        """Mediana móvil"""
        return data.rolling(window=self._window).median()
    
    def quantile(self, data: pd.Series, q: float) -> pd.Series:
        """Cuantil móvil"""
        return data.rolling(window=self._window).quantile(q)
    
    def skew(self, data: pd.Series) -> pd.Series:
        """Asimetría móvil"""
        return data.rolling(window=self._window).skew()
    
    def kurt(self, data: pd.Series) -> pd.Series:
        """Curtosis móvil"""
        return data.rolling(window=self._window).kurt()
    
    def range(self, data: pd.Series) -> pd.Series:
        """Rango móvil (max - min)"""
        return self.max(data) - self.min(data)
    
    def iqr(self, data: pd.Series) -> pd.Series:
        """Rango intercuartil móvil (Q75 - Q25)"""
        q75 = self.quantile(data, 0.75)
        q25 = self.quantile(data, 0.25)
        return q75 - q25
    
    def coefficient_of_variation(self, data: pd.Series) -> pd.Series:
        """Coeficiente de variación móvil (std/mean)"""
        mean = self.mean(data)
        std = self.std(data)
        return std / mean
    
    def calculate_all_stats(self, data: pd.Series) -> pd.DataFrame:
        """
        Calcular todas las estadísticas disponibles
        
        Args:
            data: Serie de datos
            
        Returns:
            DataFrame con todas las estadísticas
        """
        return pd.DataFrame({
            'mean': self.mean(data),
            'std': self.std(data),
            'var': self.var(data),
            'min': self.min(data),
            'max': self.max(data),
            'median': self.median(data),
            'q25': self.quantile(data, 0.25),
            'q75': self.quantile(data, 0.75),
            'range': self.range(data),
            'iqr': self.iqr(data),
            'skew': self.skew(data),
            'kurt': self.kurt(data),
            'cv': self.coefficient_of_variation(data)
        }, index=data.index)


# Funciones de conveniencia
def zscore(data: Union[pd.Series, np.ndarray], window: int) -> pd.Series:
    """
    Función de conveniencia para Z-Score
    
    Args:
        data: Serie de datos
        window: Ventana de cálculo
        
    Returns:
        Z-Score calculado
    """
    return ZScore(window).calculate(data)


def bollinger_bands(data: Union[pd.Series, np.ndarray], window: int, 
                   std_dev: float = 2.0) -> pd.DataFrame:
    """
    Función de conveniencia para Bandas de Bollinger
    
    Args:
        data: Serie de precios
        window: Ventana de cálculo
        std_dev: Desviaciones estándar
        
    Returns:
        DataFrame con bandas
    """
    return BollingerBands(window, std_dev).calculate(data)


def percentile_rank(data: Union[pd.Series, np.ndarray], window: int) -> pd.Series:
    """
    Función de conveniencia para Percentil Rank
    
    Args:
        data: Serie de datos
        window: Ventana de cálculo
        
    Returns:
        Percentiles calculados
    """
    return PercentileRank(window).calculate(data)
