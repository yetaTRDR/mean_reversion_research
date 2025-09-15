"""
Configuración centralizada del sistema

Esta clase demuestra el patrón Singleton para gestionar
la configuración global del sistema de trading.
"""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path
from threading import Lock


class Config:
    """
    Clase Singleton para gestionar la configuración del sistema
    
    Permite cargar configuración desde archivos JSON, variables de entorno
    y valores por defecto, con una interfaz unificada.
    """
    
    _instance: Optional['Config'] = None
    _lock = Lock()
    
    def __new__(cls) -> 'Config':
        """Implementación del patrón Singleton"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Constructor que se ejecuta solo una vez"""
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self._config: Dict[str, Any] = {}
        self._load_default_config()
        self._load_config_file()
        self._load_environment_variables()
    
    def _load_default_config(self) -> None:
        """Cargar configuración por defecto"""
        self._config = {
            # Configuración de datos
            "data": {
                "default_symbol": "GBPNZD",
                "default_timeframe": "H4",
                "data_path": "data",
                "cache_enabled": True,
                "max_cache_size_mb": 500
            },
            
            # Configuración de estrategias
            "strategies": {
                "mean_reversion": {
                    "short_window": 25,
                    "long_window": 150,
                    "z_threshold": 2.0,
                    "rolling_window": 100,
                    "use_roc_filter": True,
                    "roc_periods": 3,
                    "roc_threshold": 0.5
                }
            },
            
            # Configuración de backtesting
            "backtesting": {
                "initial_capital": 10000.0,
                "commission": 0.001,  # 0.1%
                "slippage": 0.0001,   # 1 pip
                "risk_per_trade": 0.02  # 2% del capital
            },
            
            # Configuración de logging
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "file_enabled": False,
                "file_path": "logs/trading.log"
            },
            
            # Configuración de visualización
            "plotting": {
                "default_figsize": [12, 8],
                "style": "seaborn",
                "dpi": 100,
                "save_plots": False,
                "plots_dir": "plots"
            }
        }
    
    def _load_config_file(self) -> None:
        """Cargar configuración desde archivo JSON"""
        config_file = Path("config.json")
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                self._merge_config(file_config)
            except Exception as e:
                print(f"⚠️  Error cargando config.json: {e}")
    
    def _load_environment_variables(self) -> None:
        """Cargar configuración desde variables de entorno"""
        env_mappings = {
            'TRADING_DATA_PATH': 'data.data_path',
            'TRADING_INITIAL_CAPITAL': 'backtesting.initial_capital',
            'TRADING_LOG_LEVEL': 'logging.level',
            'TRADING_CACHE_ENABLED': 'data.cache_enabled'
        }
        
        for env_var, config_path in env_mappings.items():
            if env_var in os.environ:
                value = os.environ[env_var]
                
                # Convertir tipos básicos
                if value.lower() in ['true', 'false']:
                    value = value.lower() == 'true'
                elif value.isdigit():
                    value = int(value)
                elif self._is_float(value):
                    value = float(value)
                
                self._set_nested_value(config_path, value)
    
    def _merge_config(self, new_config: Dict[str, Any]) -> None:
        """Fusionar nueva configuración con la existente"""
        def merge_dict(base: Dict, update: Dict) -> Dict:
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    merge_dict(base[key], value)
                else:
                    base[key] = value
            return base
        
        merge_dict(self._config, new_config)
    
    def _set_nested_value(self, path: str, value: Any) -> None:
        """Establecer valor en configuración anidada usando notación de puntos"""
        keys = path.split('.')
        current = self._config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
    
    def _is_float(self, value: str) -> bool:
        """Verificar si una string puede convertirse a float"""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def get(self, path: str, default: Any = None) -> Any:
        """
        Obtener valor de configuración usando notación de puntos
        
        Args:
            path: Ruta de configuración (ej: "data.default_symbol")
            default: Valor por defecto si no existe
            
        Returns:
            Valor de configuración o default
        """
        keys = path.split('.')
        current = self._config
        
        try:
            for key in keys:
                current = current[key]
            return current
        except KeyError:
            return default
    
    def set(self, path: str, value: Any) -> None:
        """
        Establecer valor de configuración usando notación de puntos
        
        Args:
            path: Ruta de configuración
            value: Nuevo valor
        """
        self._set_nested_value(path, value)
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """
        Obtener una sección completa de configuración
        
        Args:
            section: Nombre de la sección
            
        Returns:
            Diccionario con la configuración de la sección
        """
        return self._config.get(section, {}).copy()
    
    def save_to_file(self, filename: str = "config.json") -> None:
        """
        Guardar configuración actual a archivo JSON
        
        Args:
            filename: Nombre del archivo
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
            print(f"✅ Configuración guardada en {filename}")
        except Exception as e:
            print(f"❌ Error guardando configuración: {e}")
    
    def reset_to_defaults(self) -> None:
        """Resetear configuración a valores por defecto"""
        self._config.clear()
        self._load_default_config()
    
    def validate(self) -> List[str]:
        """
        Validar configuración actual
        
        Returns:
            Lista de errores encontrados (vacía si todo está bien)
        """
        errors = []
        
        # Validar configuración de datos
        data_path = Path(self.get('data.data_path', 'data'))
        if not data_path.exists():
            errors.append(f"Directorio de datos no existe: {data_path}")
        
        # Validar configuración de backtesting
        initial_capital = self.get('backtesting.initial_capital', 0)
        if initial_capital <= 0:
            errors.append("Capital inicial debe ser mayor que 0")
        
        commission = self.get('backtesting.commission', 0)
        if commission < 0 or commission > 0.1:
            errors.append("Comisión debe estar entre 0 y 0.1 (10%)")
        
        # Validar configuración de estrategias
        z_threshold = self.get('strategies.mean_reversion.z_threshold', 0)
        if z_threshold <= 0:
            errors.append("Z-threshold debe ser mayor que 0")
        
        return errors
    
    def print_config(self) -> None:
        """Imprimir configuración actual de forma legible"""
        def print_nested(d: Dict, indent: int = 0):
            for key, value in d.items():
                if isinstance(value, dict):
                    print("  " * indent + f"📁 {key}:")
                    print_nested(value, indent + 1)
                else:
                    print("  " * indent + f"🔧 {key}: {value}")
        
        print("⚙️  Configuración actual:")
        print_nested(self._config)
    
    def __str__(self) -> str:
        """Representación string de la configuración"""
        return f"Config(sections={list(self._config.keys())})"
    
    def __repr__(self) -> str:
        """Representación detallada de la configuración"""
        return f"Config(total_keys={len(self._config)})"


# Función de conveniencia para acceso global
def get_config() -> Config:
    """
    Obtener instancia global de configuración
    
    Returns:
        Instancia singleton de Config
    """
    return Config()
