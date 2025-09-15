"""
Utilidades para carga y procesamiento de datos

Funciones de conveniencia para cargar y procesar datos financieros,
eliminando duplicaciones y centralizando la lógica de datos.
"""

import pandas as pd
import numpy as np
from typing import Union, Optional
from pathlib import Path


def standardize(X: Union[pd.DataFrame, pd.Series, np.ndarray]) -> Union[pd.DataFrame, pd.Series, np.ndarray]:
    """
    Estandarizar datos (Z-score normalización)
    
    Convierte los datos para que tengan media 0 y desviación estándar 1.
    Migrado desde tools.data_processing para eliminar duplicación.
    
    Args:
        X: Datos a estandarizar (DataFrame, Series o array)
        
    Returns:
        Datos estandarizados del mismo tipo que la entrada
    """
    # Calcular media y desviación estándar
    if isinstance(X, (pd.DataFrame, pd.Series)):
        mu = X.mean(axis=0)
        std = X.std(axis=0)
        
        # Evitar división por cero
        if isinstance(std, pd.Series):
            std = std.where(std != 0, 1)
        else:
            std = std if std != 0 else 1
            
        # Estandarizar
        XS = (X - mu) / std
        
    elif isinstance(X, np.ndarray):
        mu = X.mean(axis=0)
        std = X.std(axis=0)
        
        # Evitar división por cero
        std = np.where(std == 0, 1, std)
        
        # Estandarizar
        XS = (X - mu) / std
        
    else:
        raise TypeError("X debe ser DataFrame, Series o ndarray")
    
    return XS


def load_forex_data(symbol: str, timeframe: str, data_path: str = "data") -> pd.DataFrame:
    """
    Función de conveniencia para cargar datos Forex
    
    Reemplaza la función dataprep2 original con mejor estructura.
    
    Args:
        symbol: Símbolo del par de divisas
        timeframe: Marco temporal
        data_path: Directorio de datos
        
    Returns:
        DataFrame con datos OHLCV procesados
        
    Raises:
        FileNotFoundError: Si el archivo no existe
    """
    # Construir ruta del archivo
    file_path = Path(data_path) / symbol / f"{symbol}-{timeframe}.csv"
    
    if not file_path.exists():
        raise FileNotFoundError(f"Archivo no encontrado: {file_path}")
    
    # Leer y procesar datos
    df = pd.read_csv(file_path)
    df.columns = ["date", "time", "open", "high", "low", "close", "volume"]
    df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"])
    df = df[["datetime", "open", "high", "low", "close", "volume"]]
    df.set_index("datetime", inplace=True)
    
    return df


def validate_ohlcv_data(data: pd.DataFrame, raise_on_error: bool = True) -> bool:
    """
    Validar datos OHLCV
    
    Args:
        data: DataFrame con datos OHLCV
        raise_on_error: Si lanzar excepción en caso de error
        
    Returns:
        True si los datos son válidos
        
    Raises:
        ValueError: Si los datos no son válidos y raise_on_error=True
    """
    errors = []
    
    # Verificar columnas requeridas
    required_columns = ['open', 'high', 'low', 'close', 'volume']
    missing_cols = [col for col in required_columns if col not in data.columns]
    if missing_cols:
        errors.append(f"Faltan columnas: {missing_cols}")
    
    if not errors:  # Solo verificar si tenemos las columnas
        # Verificar que high >= low
        invalid_hl = data['high'] < data['low']
        if invalid_hl.any():
            count = invalid_hl.sum()
            errors.append(f"Encontrados {count} registros con high < low")
        
        # Verificar que open y close estén entre high y low
        invalid_ohlc = ((data['open'] > data['high']) | 
                       (data['open'] < data['low']) |
                       (data['close'] > data['high']) | 
                       (data['close'] < data['low']))
        
        if invalid_ohlc.any():
            count = invalid_ohlc.sum()
            errors.append(f"Encontrados {count} registros con OHLC inconsistente")
        
        # Verificar valores negativos
        negative_values = (data[['open', 'high', 'low', 'close']] < 0).any(axis=1)
        if negative_values.any():
            count = negative_values.sum()
            errors.append(f"Encontrados {count} registros con precios negativos")
    
    # Manejar errores
    if errors:
        error_msg = "; ".join(errors)
        if raise_on_error:
            raise ValueError(f"Datos OHLCV inválidos: {error_msg}")
        return False
    
    return True


def resample_ohlcv(data: pd.DataFrame, timeframe: str, 
                   aggregation: Optional[dict] = None) -> pd.DataFrame:
    """
    Remuestrear datos OHLCV a diferente marco temporal
    
    Args:
        data: DataFrame con datos OHLCV
        timeframe: Nuevo marco temporal ('1H', '4H', '1D', etc.)
        aggregation: Diccionario personalizado de agregación
        
    Returns:
        DataFrame remuestreado
    """
    if aggregation is None:
        aggregation = {
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }
    
    # Remuestrear
    resampled = data.resample(timeframe).agg(aggregation)
    
    # Eliminar filas con NaN (períodos incompletos)
    resampled = resampled.dropna()
    
    return resampled


def calculate_returns(prices: pd.Series, method: str = 'simple') -> pd.Series:
    """
    Calcular retornos de una serie de precios
    
    Args:
        prices: Serie de precios
        method: Método de cálculo ('simple', 'log')
        
    Returns:
        Serie de retornos
    """
    if method == 'simple':
        returns = prices.pct_change()
    elif method == 'log':
        returns = np.log(prices / prices.shift(1))
    else:
        raise ValueError("method debe ser 'simple' o 'log'")
    
    return returns


class DataLoader:
    """
    Clase para cargar datos con configuración personalizada
    
    Alternativa orientada a objetos a las funciones individuales.
    """
    
    def __init__(self, data_path: str = "data", auto_validate: bool = True):
        """
        Constructor
        
        Args:
            data_path: Directorio base de datos
            auto_validate: Validar automáticamente los datos cargados
        """
        self.data_path = Path(data_path)
        self.auto_validate = auto_validate
    
    def load(self, symbol: str, timeframe: str) -> pd.DataFrame:
        """
        Cargar datos para un símbolo y marco temporal
        
        Args:
            symbol: Símbolo del instrumento
            timeframe: Marco temporal
            
        Returns:
            DataFrame con datos cargados
        """
        data = load_forex_data(symbol, timeframe, str(self.data_path))
        
        if self.auto_validate:
            validate_ohlcv_data(data)
        
        return data
    
    def load_multiple(self, symbols: list, timeframe: str) -> dict:
        """
        Cargar datos para múltiples símbolos
        
        Args:
            symbols: Lista de símbolos
            timeframe: Marco temporal
            
        Returns:
            Diccionario {symbol: DataFrame}
        """
        data_dict = {}
        
        for symbol in symbols:
            try:
                data_dict[symbol] = self.load(symbol, timeframe)
            except FileNotFoundError:
                print(f"⚠️  Datos no encontrados para {symbol}")
                continue
        
        return data_dict
