"""
Indicadores de Momentum

Implementación de indicadores que miden la velocidad y dirección
del cambio de precios:
- RSI (Relative Strength Index)
- ROC (Rate of Change)
- Stochastic Oscillator
- MACD (Moving Average Convergence Divergence)
"""

import pandas as pd
import numpy as np
from typing import Union, Tuple, Optional
from abc import ABC, abstractmethod


class MomentumIndicatorBase(ABC):
    """
    Clase base para indicadores de momentum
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


class RSI(MomentumIndicatorBase):
    """
    Relative Strength Index (RSI)
    
    Oscilador de momentum que mide la velocidad y magnitud
    de los cambios de precio. Valores entre 0 y 100.
    """
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular RSI
        
        Args:
            data: Serie de precios de cierre
            
        Returns:
            Serie con valores RSI (0-100)
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        # Calcular cambios de precio
        delta = data.diff()
        
        # Separar ganancias y pérdidas
        gains = delta.where(delta > 0, 0)
        losses = -delta.where(delta < 0, 0)
        
        # Calcular medias móviles exponenciales
        avg_gains = gains.ewm(span=self._window, adjust=False).mean()
        avg_losses = losses.ewm(span=self._window, adjust=False).mean()
        
        # Calcular RS (Relative Strength)
        rs = avg_gains / avg_losses
        
        # Calcular RSI
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def get_signals(self, data: Union[pd.Series, np.ndarray], 
                   overbought: float = 70, oversold: float = 30) -> pd.DataFrame:
        """
        Generar señales basadas en RSI
        
        Args:
            data: Serie de precios
            overbought: Nivel de sobrecompra (default: 70)
            oversold: Nivel de sobreventa (default: 30)
            
        Returns:
            DataFrame con señales
        """
        rsi_values = self.calculate(data)
        
        return pd.DataFrame({
            'rsi': rsi_values,
            'overbought': rsi_values >= overbought,
            'oversold': rsi_values <= oversold,
            'bullish_divergence': self._detect_bullish_divergence(data, rsi_values),
            'bearish_divergence': self._detect_bearish_divergence(data, rsi_values)
        }, index=rsi_values.index)
    
    def _detect_bullish_divergence(self, price: pd.Series, rsi: pd.Series) -> pd.Series:
        """Detectar divergencia alcista (precio baja, RSI sube)"""
        # Implementación simplificada
        price_trend = price.rolling(window=10).apply(lambda x: x.iloc[-1] < x.iloc[0])
        rsi_trend = rsi.rolling(window=10).apply(lambda x: x.iloc[-1] > x.iloc[0])
        
        return (price_trend == 1) & (rsi_trend == 1)
    
    def _detect_bearish_divergence(self, price: pd.Series, rsi: pd.Series) -> pd.Series:
        """Detectar divergencia bajista (precio sube, RSI baja)"""
        # Implementación simplificada
        price_trend = price.rolling(window=10).apply(lambda x: x.iloc[-1] > x.iloc[0])
        rsi_trend = rsi.rolling(window=10).apply(lambda x: x.iloc[-1] < x.iloc[0])
        
        return (price_trend == 1) & (rsi_trend == 1)


class ROC(MomentumIndicatorBase):
    """
    Rate of Change (ROC)
    
    Mide el porcentaje de cambio entre el precio actual
    y el precio n períodos atrás.
    """
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.Series:
        """
        Calcular ROC
        
        Args:
            data: Serie de precios
            
        Returns:
            Serie con valores ROC en porcentaje
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        # ROC = ((Precio_actual - Precio_n_periodos_atras) / Precio_n_periodos_atras) * 100
        roc = ((data - data.shift(self._window)) / data.shift(self._window)) * 100
        
        return roc
    
    def get_momentum_signals(self, data: Union[pd.Series, np.ndarray],
                           threshold: float = 2.0) -> pd.DataFrame:
        """
        Generar señales de momentum basadas en ROC
        
        Args:
            data: Serie de precios
            threshold: Umbral para señales (default: 2.0%)
            
        Returns:
            DataFrame con señales
        """
        roc_values = self.calculate(data)
        
        # Calcular media móvil del ROC para filtrar ruido
        roc_ma = roc_values.rolling(window=5).mean()
        
        return pd.DataFrame({
            'roc': roc_values,
            'roc_ma': roc_ma,
            'strong_bullish': roc_values > threshold,
            'strong_bearish': roc_values < -threshold,
            'momentum_up': (roc_values > 0) & (roc_values > roc_ma),
            'momentum_down': (roc_values < 0) & (roc_values < roc_ma),
            'momentum_weakening': abs(roc_values) < abs(roc_values.shift(1))
        }, index=roc_values.index)


class Stochastic:
    """
    Stochastic Oscillator
    
    Compara el precio de cierre actual con el rango de precios
    durante un período específico.
    """
    
    def __init__(self, k_window: int = 14, d_window: int = 3):
        """
        Constructor para Stochastic
        
        Args:
            k_window: Ventana para %K
            d_window: Ventana para %D (suavizado de %K)
        """
        if k_window <= 0 or d_window <= 0:
            raise ValueError("Las ventanas deben ser mayores que 0")
        
        self._k_window = k_window
        self._d_window = d_window
    
    @property
    def k_window(self) -> int:
        return self._k_window
    
    @property
    def d_window(self) -> int:
        return self._d_window
    
    def calculate(self, high: pd.Series, low: pd.Series, 
                 close: pd.Series) -> pd.DataFrame:
        """
        Calcular Stochastic %K y %D
        
        Args:
            high: Serie de precios máximos
            low: Serie de precios mínimos
            close: Serie de precios de cierre
            
        Returns:
            DataFrame con %K y %D
        """
        # Calcular máximo y mínimo en la ventana
        lowest_low = low.rolling(window=self._k_window).min()
        highest_high = high.rolling(window=self._k_window).max()
        
        # Calcular %K
        k_percent = 100 * (close - lowest_low) / (highest_high - lowest_low)
        
        # Calcular %D (media móvil de %K)
        d_percent = k_percent.rolling(window=self._d_window).mean()
        
        return pd.DataFrame({
            'stoch_k': k_percent,
            'stoch_d': d_percent
        }, index=close.index)
    
    def get_signals(self, high: pd.Series, low: pd.Series, close: pd.Series,
                   overbought: float = 80, oversold: float = 20) -> pd.DataFrame:
        """
        Generar señales basadas en Stochastic
        
        Args:
            high: Serie de máximos
            low: Serie de mínimos
            close: Serie de cierres
            overbought: Nivel de sobrecompra
            oversold: Nivel de sobreventa
            
        Returns:
            DataFrame con señales
        """
        stoch = self.calculate(high, low, close)
        
        # Señales de cruce
        k_above_d = stoch['stoch_k'] > stoch['stoch_d']
        k_above_d_prev = k_above_d.shift(1)
        
        bullish_crossover = k_above_d & ~k_above_d_prev
        bearish_crossover = ~k_above_d & k_above_d_prev
        
        signals = stoch.copy()
        signals['overbought'] = stoch['stoch_d'] >= overbought
        signals['oversold'] = stoch['stoch_d'] <= oversold
        signals['bullish_crossover'] = bullish_crossover
        signals['bearish_crossover'] = bearish_crossover
        signals['bullish_signal'] = bullish_crossover & (stoch['stoch_d'] <= oversold)
        signals['bearish_signal'] = bearish_crossover & (stoch['stoch_d'] >= overbought)
        
        return signals


class MACD:
    """
    Moving Average Convergence Divergence (MACD)
    
    Indicador de momentum que sigue tendencias,
    basado en la relación entre dos medias móviles.
    """
    
    def __init__(self, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9):
        """
        Constructor para MACD
        
        Args:
            fast_period: Período para EMA rápida
            slow_period: Período para EMA lenta
            signal_period: Período para línea de señal
        """
        if fast_period >= slow_period:
            raise ValueError("El período rápido debe ser menor que el lento")
        
        self._fast_period = fast_period
        self._slow_period = slow_period
        self._signal_period = signal_period
    
    @property
    def fast_period(self) -> int:
        return self._fast_period
    
    @property
    def slow_period(self) -> int:
        return self._slow_period
    
    @property
    def signal_period(self) -> int:
        return self._signal_period
    
    def calculate(self, data: Union[pd.Series, np.ndarray]) -> pd.DataFrame:
        """
        Calcular MACD
        
        Args:
            data: Serie de precios de cierre
            
        Returns:
            DataFrame con MACD, Signal y Histogram
        """
        if isinstance(data, np.ndarray):
            data = pd.Series(data)
        
        # Calcular EMAs
        ema_fast = data.ewm(span=self._fast_period).mean()
        ema_slow = data.ewm(span=self._slow_period).mean()
        
        # Calcular MACD
        macd_line = ema_fast - ema_slow
        
        # Calcular línea de señal (EMA del MACD)
        signal_line = macd_line.ewm(span=self._signal_period).mean()
        
        # Calcular histograma
        histogram = macd_line - signal_line
        
        return pd.DataFrame({
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }, index=data.index)
    
    def get_signals(self, data: Union[pd.Series, np.ndarray]) -> pd.DataFrame:
        """
        Generar señales basadas en MACD
        
        Args:
            data: Serie de precios
            
        Returns:
            DataFrame con señales
        """
        macd_data = self.calculate(data)
        
        # Señales de cruce
        macd_above_signal = macd_data['macd'] > macd_data['signal']
        macd_above_signal_prev = macd_above_signal.shift(1)
        
        bullish_crossover = macd_above_signal & ~macd_above_signal_prev
        bearish_crossover = ~macd_above_signal & macd_above_signal_prev
        
        # Señales de línea cero
        macd_above_zero = macd_data['macd'] > 0
        macd_above_zero_prev = macd_above_zero.shift(1)
        
        bullish_zero_cross = macd_above_zero & ~macd_above_zero_prev
        bearish_zero_cross = ~macd_above_zero & macd_above_zero_prev
        
        # Divergencias del histograma
        histogram_increasing = macd_data['histogram'] > macd_data['histogram'].shift(1)
        histogram_decreasing = macd_data['histogram'] < macd_data['histogram'].shift(1)
        
        signals = macd_data.copy()
        signals['bullish_crossover'] = bullish_crossover
        signals['bearish_crossover'] = bearish_crossover
        signals['bullish_zero_cross'] = bullish_zero_cross
        signals['bearish_zero_cross'] = bearish_zero_cross
        signals['histogram_increasing'] = histogram_increasing
        signals['histogram_decreasing'] = histogram_decreasing
        signals['strong_bullish'] = bullish_crossover & (macd_data['macd'] > 0)
        signals['strong_bearish'] = bearish_crossover & (macd_data['macd'] < 0)
        
        return signals


# Funciones de conveniencia
def rsi(data: Union[pd.Series, np.ndarray], window: int = 14) -> pd.Series:
    """
    Función de conveniencia para RSI
    
    Args:
        data: Serie de precios
        window: Ventana de cálculo
        
    Returns:
        RSI calculado
    """
    return RSI(window).calculate(data)


def roc(data: Union[pd.Series, np.ndarray], window: int = 12) -> pd.Series:
    """
    Función de conveniencia para ROC
    
    Args:
        data: Serie de precios
        window: Ventana de cálculo
        
    Returns:
        ROC calculado
    """
    return ROC(window).calculate(data)


def stochastic(high: pd.Series, low: pd.Series, close: pd.Series,
              k_window: int = 14, d_window: int = 3) -> pd.DataFrame:
    """
    Función de conveniencia para Stochastic
    
    Args:
        high: Serie de máximos
        low: Serie de mínimos
        close: Serie de cierres
        k_window: Ventana para %K
        d_window: Ventana para %D
        
    Returns:
        DataFrame con %K y %D
    """
    return Stochastic(k_window, d_window).calculate(high, low, close)


def macd(data: Union[pd.Series, np.ndarray], fast: int = 12, 
         slow: int = 26, signal: int = 9) -> pd.DataFrame:
    """
    Función de conveniencia para MACD
    
    Args:
        data: Serie de precios
        fast: Período EMA rápida
        slow: Período EMA lenta
        signal: Período línea de señal
        
    Returns:
        DataFrame con MACD
    """
    return MACD(fast, slow, signal).calculate(data)
