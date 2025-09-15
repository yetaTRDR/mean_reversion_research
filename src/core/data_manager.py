"""
DataManager - Gestor de datos con patrón Singleton

Esta clase demuestra:
1. Singleton Pattern: Una sola instancia para gestionar datos
2. Encapsulación: Datos protegidos con acceso controlado
3. Factory Method: Métodos para crear diferentes tipos de datos
4. Caching: Almacenamiento en caché para optimizar performance

Ejemplo de uso:
    data_manager = DataManager()
    data = data_manager.load_forex_data("GBPNZD", "H4")
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple, List
from pathlib import Path
import logging
from datetime import datetime, timedelta
from threading import Lock


class DataManager:
    """
    Gestor centralizado de datos financieros
    
    Implementa el patrón Singleton para asegurar una sola instancia
    y gestionar eficientemente el acceso a los datos.
    
    Principios de POO demostrados:
    - Singleton: Una sola instancia global
    - Encapsulación: Datos protegidos y acceso controlado
    - Caching: Optimización de acceso a datos
    """
    
    _instance: Optional['DataManager'] = None
    _lock = Lock()  # Para thread safety
    
    def __new__(cls) -> 'DataManager':
        """
        Implementación del patrón Singleton
        
        Returns:
            La única instancia de DataManager
        """
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        Constructor que se ejecuta solo una vez
        """
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self._data_cache: Dict[str, pd.DataFrame] = {}
        self._data_path = Path("data")
        self._logger = logging.getLogger(__name__)
        
        # Configurar logging
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)
            self._logger.setLevel(logging.INFO)
    
    def load_forex_data(self, symbol: str, timeframe: str, 
                       start_date: Optional[str] = None,
                       end_date: Optional[str] = None,
                       use_cache: bool = True) -> pd.DataFrame:
        """
        Cargar datos de Forex desde archivos CSV
        
        Args:
            symbol: Símbolo del par de divisas (ej: "GBPNZD")
            timeframe: Marco temporal (ej: "H1", "H4", "D1")
            start_date: Fecha de inicio (formato: "YYYY-MM-DD")
            end_date: Fecha de fin (formato: "YYYY-MM-DD")
            use_cache: Si usar caché para optimizar acceso
            
        Returns:
            DataFrame con datos OHLCV procesados
            
        Raises:
            FileNotFoundError: Si el archivo no existe
            ValueError: Si los datos no son válidos
        """
        # Crear clave de caché
        cache_key = f"{symbol}_{timeframe}_{start_date}_{end_date}"
        
        # Verificar caché
        if use_cache and cache_key in self._data_cache:
            self._logger.info(f"Datos obtenidos desde caché: {cache_key}")
            return self._data_cache[cache_key].copy()
        
        # Construir ruta del archivo
        file_path = self._data_path / symbol / f"{symbol}-{timeframe}.csv"
        
        if not file_path.exists():
            raise FileNotFoundError(f"Archivo no encontrado: {file_path}")
        
        try:
            # Cargar datos directamente (eliminando dependencia de tools)
            data = self._load_csv_data(file_path)
            
            # Filtrar por fechas si se especifican
            if start_date:
                data = data[data.index >= start_date]
            if end_date:
                data = data[data.index <= end_date]
            
            # Validar datos
            self._validate_ohlcv_data(data)
            
            # Almacenar en caché
            if use_cache:
                self._data_cache[cache_key] = data.copy()
            
            self._logger.info(f"Datos cargados exitosamente: {symbol} {timeframe} "
                            f"({len(data)} registros)")
            
            return data
            
        except Exception as e:
            self._logger.error(f"Error cargando datos {symbol} {timeframe}: {e}")
            raise
    
    def _load_csv_data(self, file_path: Path) -> pd.DataFrame:
        """
        Cargar y procesar datos CSV (integra funcionalidad de dataprep2)
        
        Args:
            file_path: Ruta al archivo CSV
            
        Returns:
            DataFrame procesado con índice datetime
        """
        # Leer CSV
        df = pd.read_csv(file_path)
        
        # Establecer nombres de columnas estándar
        df.columns = ["date", "time", "open", "high", "low", "close", "volume"]
        
        # Crear índice datetime
        df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"])
        
        # Seleccionar columnas relevantes y establecer índice
        df = df[["datetime", "open", "high", "low", "close", "volume"]]
        df.set_index("datetime", inplace=True)
        
        return df
    
    def _validate_ohlcv_data(self, data: pd.DataFrame) -> None:
        """
        Validar que los datos OHLCV sean consistentes
        
        Args:
            data: DataFrame a validar
            
        Raises:
            ValueError: Si los datos no son válidos
        """
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        
        # Verificar columnas requeridas
        missing_cols = [col for col in required_columns if col not in data.columns]
        if missing_cols:
            raise ValueError(f"Faltan columnas: {missing_cols}")
        
        # Verificar que high >= low
        invalid_hl = data['high'] < data['low']
        if invalid_hl.any():
            count = invalid_hl.sum()
            raise ValueError(f"Encontrados {count} registros con high < low")
        
        # Verificar que open y close estén entre high y low
        invalid_ohlc = ((data['open'] > data['high']) | 
                       (data['open'] < data['low']) |
                       (data['close'] > data['high']) | 
                       (data['close'] < data['low']))
        
        if invalid_ohlc.any():
            count = invalid_ohlc.sum()
            raise ValueError(f"Encontrados {count} registros con OHLC inconsistente")
        
        # Verificar valores negativos
        negative_values = (data[['open', 'high', 'low', 'close']] < 0).any(axis=1)
        if negative_values.any():
            count = negative_values.sum()
            raise ValueError(f"Encontrados {count} registros con precios negativos")
    
    def get_market_hours(self, symbol: str) -> Dict[str, str]:
        """
        Obtener horarios de mercado para un símbolo
        
        Args:
            symbol: Símbolo del instrumento
            
        Returns:
            Diccionario con horarios de apertura y cierre
        """
        # Horarios simplificados para Forex (24/5)
        forex_pairs = ["EURUSD", "GBPUSD", "USDJPY", "GBPNZD", "AUDUSD"]
        
        if any(pair in symbol.upper() for pair in forex_pairs):
            return {
                "market_open": "00:00",
                "market_close": "23:59",
                "timezone": "UTC",
                "trading_days": "Monday-Friday"
            }
        
        # Horarios por defecto
        return {
            "market_open": "09:30",
            "market_close": "16:00", 
            "timezone": "EST",
            "trading_days": "Monday-Friday"
        }
    
    def get_data_info(self, symbol: str, timeframe: str) -> Dict[str, any]:
        """
        Obtener información sobre un dataset
        
        Args:
            symbol: Símbolo del instrumento
            timeframe: Marco temporal
            
        Returns:
            Diccionario con información del dataset
        """
        try:
            data = self.load_forex_data(symbol, timeframe)
            
            return {
                "symbol": symbol,
                "timeframe": timeframe,
                "total_records": len(data),
                "date_range": {
                    "start": data.index.min().strftime("%Y-%m-%d"),
                    "end": data.index.max().strftime("%Y-%m-%d")
                },
                "price_range": {
                    "min": data['low'].min(),
                    "max": data['high'].max()
                },
                "avg_volume": data['volume'].mean(),
                "missing_values": data.isnull().sum().to_dict()
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def clear_cache(self) -> None:
        """
        Limpiar la caché de datos
        """
        self._data_cache.clear()
        self._logger.info("Caché de datos limpiada")
    
    def get_cache_info(self) -> Dict[str, any]:
        """
        Obtener información sobre la caché
        
        Returns:
            Información sobre el estado de la caché
        """
        return {
            "cached_datasets": len(self._data_cache),
            "cache_keys": list(self._data_cache.keys()),
            "memory_usage_mb": sum(
                df.memory_usage(deep=True).sum() 
                for df in self._data_cache.values()
            ) / (1024 * 1024)
        }
    
    def export_data(self, data: pd.DataFrame, filename: str, 
                   format: str = "csv") -> None:
        """
        Exportar datos a archivo
        
        Args:
            data: DataFrame a exportar
            filename: Nombre del archivo
            format: Formato de exportación ("csv", "json", "parquet")
        """
        export_path = Path("exports")
        export_path.mkdir(exist_ok=True)
        
        file_path = export_path / filename
        
        if format.lower() == "csv":
            data.to_csv(file_path)
        elif format.lower() == "json":
            data.to_json(file_path, orient="index", date_format="iso")
        elif format.lower() == "parquet":
            data.to_parquet(file_path)
        else:
            raise ValueError(f"Formato no soportado: {format}")
        
        self._logger.info(f"Datos exportados a: {file_path}")
    
    def __str__(self) -> str:
        """Representación string del DataManager"""
        return f"DataManager(cached_datasets={len(self._data_cache)})"
    
    def __repr__(self) -> str:
        """Representación detallada del DataManager"""
        return (f"DataManager(data_path='{self._data_path}', "
                f"cached_datasets={len(self._data_cache)})")
