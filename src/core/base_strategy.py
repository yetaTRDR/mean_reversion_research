"""
Clase abstracta BaseStrategy - Patrón Template Method

Esta clase demuestra:
1. Abstracción: Define la interfaz común para todas las estrategias
2. Template Method: Define el flujo general de ejecución
3. Polimorfismo: Permite usar diferentes estrategias de forma intercambiable

Ejemplo de uso:
    class MiEstrategia(BaseStrategy):
        def generate_signals(self, data):
            # Implementación específica
            return signals
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import pandas as pd
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Signal:
    """
    Clase que representa una señal de trading
    
    Atributos:
        timestamp: Momento de la señal
        action: Tipo de acción ('BUY', 'SELL', 'HOLD')
        strength: Fuerza de la señal (0.0 a 1.0)
        price: Precio al que se genera la señal
        metadata: Información adicional
    """
    timestamp: datetime
    action: str  # 'BUY', 'SELL', 'HOLD'
    strength: float
    price: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        
        # Validaciones
        if self.action not in ['BUY', 'SELL', 'HOLD']:
            raise ValueError(f"Acción inválida: {self.action}")
        
        if not 0.0 <= self.strength <= 1.0:
            raise ValueError(f"Fuerza debe estar entre 0.0 y 1.0: {self.strength}")


class BaseStrategy(ABC):
    """
    Clase abstracta que define la interfaz común para todas las estrategias
    
    Esta clase implementa el patrón Template Method, definiendo el flujo
    general de ejecución mientras permite que las subclases implementen
    los detalles específicos.
    
    Principios de POO demostrados:
    - Abstracción: Define métodos abstractos que deben implementar las subclases
    - Encapsulación: Atributos privados y métodos de acceso controlado
    - Template Method: run() define el flujo, subclases implementan detalles
    """
    
    def __init__(self, name: str, parameters: Dict[str, Any] = None):
        """
        Constructor base para todas las estrategias
        
        Args:
            name: Nombre identificativo de la estrategia
            parameters: Parámetros de configuración específicos
        """
        self._name = name
        self._parameters = parameters or {}
        self._signals: List[Signal] = []
        self._is_initialized = False
        
    @property
    def name(self) -> str:
        """Getter para el nombre de la estrategia"""
        return self._name
    
    @property
    def parameters(self) -> Dict[str, Any]:
        """Getter para los parámetros (devuelve copia para evitar modificaciones)"""
        return self._parameters.copy()
    
    @property
    def signals(self) -> List[Signal]:
        """Getter para las señales generadas"""
        return self._signals.copy()
    
    def set_parameter(self, key: str, value: Any) -> None:
        """
        Setter para actualizar un parámetro específico
        
        Args:
            key: Nombre del parámetro
            value: Nuevo valor
        """
        self._parameters[key] = value
        self._is_initialized = False  # Requiere reinicialización
    
    def get_parameter(self, key: str, default: Any = None) -> Any:
        """
        Getter para obtener un parámetro específico
        
        Args:
            key: Nombre del parámetro
            default: Valor por defecto si no existe
            
        Returns:
            Valor del parámetro o default
        """
        return self._parameters.get(key, default)
    
    # Template Method Pattern
    def run(self, data: pd.DataFrame) -> List[Signal]:
        """
        Método principal que ejecuta la estrategia (Template Method)
        
        Define el flujo general:
        1. Validar datos
        2. Inicializar si es necesario
        3. Generar señales
        4. Post-procesar señales
        
        Args:
            data: DataFrame con datos OHLCV
            
        Returns:
            Lista de señales generadas
        """
        # Paso 1: Validar datos de entrada
        self._validate_data(data)
        
        # Paso 2: Inicializar estrategia si es necesario
        if not self._is_initialized:
            self.initialize(data)
            self._is_initialized = True
        
        # Paso 3: Generar señales (método abstracto)
        signals = self.generate_signals(data)
        
        # Paso 4: Post-procesar señales
        processed_signals = self._post_process_signals(signals)
        
        # Almacenar señales
        self._signals.extend(processed_signals)
        
        return processed_signals
    
    def _validate_data(self, data: pd.DataFrame) -> None:
        """
        Validar que los datos de entrada sean correctos
        
        Args:
            data: DataFrame a validar
            
        Raises:
            ValueError: Si los datos no son válidos
        """
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        missing_columns = [col for col in required_columns if col not in data.columns]
        
        if missing_columns:
            raise ValueError(f"Faltan columnas requeridas: {missing_columns}")
        
        if data.empty:
            raise ValueError("Los datos están vacíos")
        
        if data.isnull().any().any():
            raise ValueError("Los datos contienen valores nulos")
    
    def _post_process_signals(self, signals: List[Signal]) -> List[Signal]:
        """
        Post-procesar las señales generadas
        
        Este método puede ser sobrescrito por las subclases para
        aplicar filtros adicionales o transformaciones.
        
        Args:
            signals: Señales originales
            
        Returns:
            Señales procesadas
        """
        # Filtrar señales duplicadas consecutivas
        if not signals:
            return signals
        
        filtered_signals = [signals[0]]
        for signal in signals[1:]:
            if signal.action != filtered_signals[-1].action:
                filtered_signals.append(signal)
        
        return filtered_signals
    
    # Métodos abstractos que deben implementar las subclases
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """
        Generar señales de trading basadas en los datos
        
        Este es el método principal que debe implementar cada estrategia.
        
        Args:
            data: DataFrame con datos OHLCV
            
        Returns:
            Lista de señales generadas
        """
        pass
    
    def initialize(self, data: pd.DataFrame) -> None:
        """
        Inicializar la estrategia con los datos históricos
        
        Este método puede ser sobrescrito por las subclases para
        realizar cálculos iniciales o configuraciones específicas.
        
        Args:
            data: DataFrame con datos históricos
        """
        pass
    
    def reset(self) -> None:
        """
        Resetear el estado de la estrategia
        """
        self._signals.clear()
        self._is_initialized = False
    
    def __str__(self) -> str:
        """Representación string de la estrategia"""
        return f"{self.__class__.__name__}(name='{self._name}', signals={len(self._signals)})"
    
    def __repr__(self) -> str:
        """Representación detallada de la estrategia"""
        return f"{self.__class__.__name__}(name='{self._name}', parameters={self._parameters})"
