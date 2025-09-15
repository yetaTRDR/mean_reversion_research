"""
MeanReversionStrategy - Implementación de estrategia de reversión a la media

Esta clase demuestra:
1. Herencia: Extiende BaseStrategy
2. Composition: Usa indicadores como componentes
3. Strategy Pattern: Implementación específica de estrategia
4. Template Method: Sigue el flujo definido en BaseStrategy

Ejemplo de uso:
    strategy = MeanReversionStrategy(
        short_window=25,
        long_window=150,
        z_threshold=2.0
    )
    signals = strategy.run(data)
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from src.core.base_strategy import BaseStrategy, Signal
from src.indicators import sma, zscore, roc
from src.indicators.statistical import NormalizedDistance


class MeanReversionSignalGenerator:
    """
    Clase que encapsula la lógica de generación de señales
    
    Demuestra:
    - Single Responsibility: Solo genera señales
    - Strategy Pattern: Diferentes métodos de generación
    """
    
    def __init__(self, z_threshold: float = 2.0):
        self.z_threshold = z_threshold
        self._logger = logging.getLogger(__name__)
    
    def generate_basic_signals(self, z_scores: pd.Series, 
                             prices: pd.Series) -> List[Signal]:
        """
        Generar señales básicas basadas en Z-score
        
        Args:
            z_scores: Serie de Z-scores
            prices: Serie de precios para obtener el precio de la señal
            
        Returns:
            Lista de señales generadas
        """
        signals = []
        
        for timestamp, z_score in z_scores.dropna().items():
            price = prices.loc[timestamp]
            
            if z_score > self.z_threshold:
                # Precio muy alto, señal de venta
                signals.append(Signal(
                    timestamp=timestamp,
                    action="SELL",
                    strength=min(abs(z_score) / self.z_threshold, 1.0),
                    price=price,
                    metadata={"z_score": z_score, "type": "basic"}
                ))
            elif z_score < -self.z_threshold:
                # Precio muy bajo, señal de compra
                signals.append(Signal(
                    timestamp=timestamp,
                    action="BUY", 
                    strength=min(abs(z_score) / self.z_threshold, 1.0),
                    price=price,
                    metadata={"z_score": z_score, "type": "basic"}
                ))
        
        return signals
    
    def generate_enhanced_signals(self, z_scores: pd.Series, 
                                roc_values: pd.Series,
                                prices: pd.Series,
                                roc_threshold: float = 0.5) -> List[Signal]:
        """
        Generar señales mejoradas con filtro de momentum (ROC)
        
        Args:
            z_scores: Serie de Z-scores
            roc_values: Serie de valores ROC
            prices: Serie de precios
            roc_threshold: Umbral para filtro ROC
            
        Returns:
            Lista de señales filtradas
        """
        signals = []
        
        # Combinar todas las series en un DataFrame para facilitar el acceso
        combined = pd.DataFrame({
            'z_score': z_scores,
            'roc': roc_values,
            'price': prices
        }).dropna()
        
        for timestamp, row in combined.iterrows():
            z_score = row['z_score']
            roc = row['roc']
            price = row['price']
            
            # Señal de venta: Z-score alto Y ROC positivo pero desacelerando
            if (z_score > self.z_threshold and 
                roc > 0 and roc < roc_threshold):
                
                signals.append(Signal(
                    timestamp=timestamp,
                    action="SELL",
                    strength=min(abs(z_score) / self.z_threshold * 0.8, 1.0),
                    price=price,
                    metadata={
                        "z_score": z_score,
                        "roc": roc,
                        "type": "enhanced"
                    }
                ))
            
            # Señal de compra: Z-score bajo Y ROC negativo pero recuperándose
            elif (z_score < -self.z_threshold and 
                  roc < 0 and roc > -roc_threshold):
                
                signals.append(Signal(
                    timestamp=timestamp,
                    action="BUY",
                    strength=min(abs(z_score) / self.z_threshold * 0.8, 1.0),
                    price=price,
                    metadata={
                        "z_score": z_score,
                        "roc": roc,
                        "type": "enhanced"
                    }
                ))
        
        return signals


class MeanReversionStrategy(BaseStrategy):
    """
    Estrategia de reversión a la media implementando múltiples enfoques
    
    Esta clase demuestra:
    - Herencia: Extiende BaseStrategy
    - Composition: Usa MeanReversionIndicators y MeanReversionSignalGenerator
    - Encapsulación: Parámetros privados con acceso controlado
    - Polimorfismo: Implementa generate_signals de BaseStrategy
    
    Enfoques implementados:
    1. Precio vs SMA única con Z-score
    2. Distancia entre SMAs normalizada
    3. Filtros de momentum con ROC
    """
    
    def __init__(self, name: str = "MeanReversion", **kwargs):
        """
        Constructor de la estrategia de Mean Reversion
        
        Args:
            name: Nombre de la estrategia
            **kwargs: Parámetros de configuración
                short_window: Ventana SMA corta (default: 25)
                long_window: Ventana SMA larga (default: 150) 
                z_threshold: Umbral Z-score (default: 2.0)
                rolling_window: Ventana para Z-score (default: 100)
                use_roc_filter: Usar filtro ROC (default: True)
                roc_periods: Períodos para ROC (default: 3)
                roc_threshold: Umbral ROC (default: 0.5)
                approach: Enfoque a usar ("basic", "enhanced", "dual")
        """
        # Parámetros por defecto
        default_params = {
            "short_window": 25,
            "long_window": 150,
            "z_threshold": 2.0,
            "rolling_window": 100,
            "use_roc_filter": True,
            "roc_periods": 3,
            "roc_threshold": 0.5,
            "approach": "enhanced"  # "basic", "enhanced", "dual"
        }
        
        # Combinar parámetros por defecto con los proporcionados
        parameters = {**default_params, **kwargs}
        
        super().__init__(name, parameters)
        
        # Componentes (Composition Pattern)
        self._signal_generator = MeanReversionSignalGenerator(
            z_threshold=self.get_parameter("z_threshold")
        )
        self._distance_calculator = NormalizedDistance(
            window=self.get_parameter("rolling_window")
        )
        
        # Cache para indicadores calculados
        self._indicator_cache: Dict[str, pd.Series] = {}
        
        self._logger = logging.getLogger(__name__)
    
    def initialize(self, data: pd.DataFrame) -> None:
        """
        Inicializar la estrategia con datos históricos
        
        Args:
            data: DataFrame con datos OHLCV
        """
        self._logger.info(f"Inicializando {self.name} con {len(data)} registros")
        
        # Pre-calcular indicadores para optimizar performance
        self._precalculate_indicators(data)
        
        self._logger.info("Estrategia inicializada correctamente")
    
    def _precalculate_indicators(self, data: pd.DataFrame) -> None:
        """
        Pre-calcular todos los indicadores necesarios
        
        Args:
            data: DataFrame con datos OHLCV
        """
        prices = data['close']
        
        # Parámetros
        short_window = self.get_parameter("short_window")
        long_window = self.get_parameter("long_window")
        rolling_window = self.get_parameter("rolling_window")
        
        # SMAs usando funciones existentes
        self._indicator_cache['sma_short'] = sma(prices, short_window)
        self._indicator_cache['sma_long'] = sma(prices, long_window)
        
        # Z-score del precio vs SMA larga
        price_deviation = prices - self._indicator_cache['sma_long']
        self._indicator_cache['z_score_price_sma'] = zscore(price_deviation, rolling_window)
        
        # Distancia normalizada entre SMAs
        self._indicator_cache['distance_smas'] = self._distance_calculator.calculate_normalized_distance(
            self._indicator_cache['sma_short'],
            self._indicator_cache['sma_long'],
            method="relative"
        )
        
        # ROC si está habilitado
        if self.get_parameter("use_roc_filter"):
            roc_periods = self.get_parameter("roc_periods")
            self._indicator_cache['roc'] = roc(prices, roc_periods)
    
    def generate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """
        Generar señales de trading (implementa método abstracto)
        
        Args:
            data: DataFrame con datos OHLCV
            
        Returns:
            Lista de señales generadas
        """
        approach = self.get_parameter("approach")
        prices = data['close']
        
        if approach == "basic":
            return self._generate_basic_signals(prices)
        elif approach == "enhanced":
            return self._generate_enhanced_signals(prices)
        elif approach == "dual":
            return self._generate_dual_signals(prices)
        else:
            raise ValueError(f"Enfoque no reconocido: {approach}")
    
    def _generate_basic_signals(self, prices: pd.Series) -> List[Signal]:
        """
        Generar señales básicas usando solo Z-score
        
        Args:
            prices: Serie de precios
            
        Returns:
            Lista de señales básicas
        """
        z_scores = self._indicator_cache['z_score_price_sma']
        return self._signal_generator.generate_basic_signals(z_scores, prices)
    
    def _generate_enhanced_signals(self, prices: pd.Series) -> List[Signal]:
        """
        Generar señales mejoradas con filtro ROC
        
        Args:
            prices: Serie de precios
            
        Returns:
            Lista de señales mejoradas
        """
        z_scores = self._indicator_cache['z_score_price_sma']
        roc_values = self._indicator_cache.get('roc', pd.Series())
        roc_threshold = self.get_parameter("roc_threshold")
        
        return self._signal_generator.generate_enhanced_signals(
            z_scores, roc_values, prices, roc_threshold
        )
    
    def _generate_dual_signals(self, prices: pd.Series) -> List[Signal]:
        """
        Generar señales combinando precio vs SMA y distancia entre SMAs
        
        Args:
            prices: Serie de precios
            
        Returns:
            Lista de señales combinadas
        """
        z_scores_price = self._indicator_cache['z_score_price_sma']
        z_scores_distance = self._indicator_cache['distance_smas']
        z_threshold = self.get_parameter("z_threshold")
        
        signals = []
        
        # Combinar ambos Z-scores
        combined = pd.DataFrame({
            'z_price': z_scores_price,
            'z_distance': z_scores_distance,
            'price': prices
        }).dropna()
        
        for timestamp, row in combined.iterrows():
            z_price = row['z_price']
            z_distance = row['z_distance']
            price = row['price']
            
            # Señal solo si ambos Z-scores están alineados
            if (z_price > z_threshold and z_distance > z_threshold):
                signals.append(Signal(
                    timestamp=timestamp,
                    action="SELL",
                    strength=min((abs(z_price) + abs(z_distance)) / (2 * z_threshold), 1.0),
                    price=price,
                    metadata={
                        "z_price": z_price,
                        "z_distance": z_distance,
                        "type": "dual"
                    }
                ))
            elif (z_price < -z_threshold and z_distance < -z_threshold):
                signals.append(Signal(
                    timestamp=timestamp,
                    action="BUY",
                    strength=min((abs(z_price) + abs(z_distance)) / (2 * z_threshold), 1.0),
                    price=price,
                    metadata={
                        "z_price": z_price,
                        "z_distance": z_distance,
                        "type": "dual"
                    }
                ))
        
        return signals
    
    def get_indicator_values(self, indicator_name: str) -> Optional[pd.Series]:
        """
        Obtener valores de un indicador calculado
        
        Args:
            indicator_name: Nombre del indicador
            
        Returns:
            Serie con valores del indicador o None si no existe
        """
        return self._indicator_cache.get(indicator_name)
    
    def get_available_indicators(self) -> List[str]:
        """
        Obtener lista de indicadores disponibles
        
        Returns:
            Lista con nombres de indicadores calculados
        """
        return list(self._indicator_cache.keys())
    
    def plot_indicators(self, data: pd.DataFrame, figsize: tuple = (12, 8)):
        """
        Visualizar indicadores y señales (requiere matplotlib)
        
        Args:
            data: DataFrame con datos OHLCV
            figsize: Tamaño de la figura
        """
        try:
            import matplotlib.pyplot as plt
            
            fig, axes = plt.subplots(3, 1, figsize=figsize, sharex=True)
            
            # Subplot 1: Precios y SMAs
            axes[0].plot(data.index, data['close'], label='Close', alpha=0.7)
            axes[0].plot(data.index, self._indicator_cache['sma_short'], 
                        label=f'SMA {self.get_parameter("short_window")}')
            axes[0].plot(data.index, self._indicator_cache['sma_long'], 
                        label=f'SMA {self.get_parameter("long_window")}')
            
            # Añadir señales
            for signal in self.signals:
                color = 'red' if signal.action == 'SELL' else 'blue'
                marker = 'v' if signal.action == 'SELL' else '^'
                axes[0].scatter(signal.timestamp, signal.price, 
                              color=color, marker=marker, s=50, alpha=0.8)
            
            axes[0].set_title(f'{self.name} - Precios y Señales')
            axes[0].legend()
            axes[0].grid(True, alpha=0.3)
            
            # Subplot 2: Z-score
            axes[1].plot(data.index, self._indicator_cache['z_score_price_sma'], 
                        label='Z-Score Price vs SMA')
            axes[1].axhline(y=self.get_parameter("z_threshold"), color='red', 
                          linestyle='--', alpha=0.7)
            axes[1].axhline(y=-self.get_parameter("z_threshold"), color='red', 
                          linestyle='--', alpha=0.7)
            axes[1].axhline(y=0, color='black', linestyle='-', alpha=0.3)
            axes[1].set_title('Z-Score')
            axes[1].legend()
            axes[1].grid(True, alpha=0.3)
            
            # Subplot 3: ROC (si está disponible)
            if 'roc' in self._indicator_cache:
                axes[2].plot(data.index, self._indicator_cache['roc'], 
                           label='ROC', color='orange')
                axes[2].axhline(y=0, color='black', linestyle='-', alpha=0.3)
                axes[2].set_title('Rate of Change (ROC)')
                axes[2].legend()
                axes[2].grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.show()
            
        except ImportError:
            self._logger.warning("Matplotlib no disponible para visualización")
    
    def __str__(self) -> str:
        """Representación string de la estrategia"""
        return (f"MeanReversionStrategy(approach='{self.get_parameter('approach')}', "
                f"signals={len(self.signals)})")
    
    def __repr__(self) -> str:
        """Representación detallada de la estrategia"""
        return (f"MeanReversionStrategy(name='{self.name}', "
                f"short_window={self.get_parameter('short_window')}, "
                f"long_window={self.get_parameter('long_window')}, "
                f"z_threshold={self.get_parameter('z_threshold')}, "
                f"approach='{self.get_parameter('approach')}')")
