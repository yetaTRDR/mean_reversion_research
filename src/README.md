# 📁 Estructura del Código Fuente

Este directorio contiene todo el código fuente del sistema de trading algorítmico, organizado siguiendo principios de **Programación Orientada a Objetos** y **patrones de diseño** profesionales.

## 🏗️ Arquitectura General

```
src/
├── 📁 core/           # Clases base y funcionalidad central
├── 📁 strategies/     # Implementaciones de estrategias de trading
├── 📁 indicators/     # Indicadores técnicos modulares
├── 📁 backtesting/    # Motor de backtesting (futuro)
└── 📁 utils/          # Utilidades y funciones auxiliares
```

## 📦 Módulos Principales

### 🔧 `core/` - Núcleo del Sistema

Contiene las **clases base** y **abstracciones fundamentales** que definen la arquitectura del sistema.

#### `base_strategy.py` - Estrategia Base Abstracta
```python
# Patrón Template Method + Abstracción
class BaseStrategy(ABC):
    """
    Clase abstracta que define la interfaz común para todas las estrategias.
    
    Patrones implementados:
    - Template Method: Define el flujo de ejecución común
    - Abstract Factory: Interface para crear estrategias
    """
    
    def run(self, data):  # Template Method
        self._validate_data(data)
        if not self._is_initialized:
            self.initialize(data)
        signals = self.generate_signals(data)  # Método abstracto
        return self._post_process_signals(signals)
    
    @abstractmethod
    def generate_signals(self, data):
        """Cada estrategia debe implementar su lógica específica"""
        pass
```

**Conceptos demostrados:**
- ✅ **Abstracción**: Define interfaz común sin implementación
- ✅ **Template Method**: Flujo común, detalles específicos en subclases
- ✅ **Encapsulación**: Métodos privados para validación y procesamiento
- ✅ **Polimorfismo**: Diferentes estrategias, misma interfaz

#### `data_manager.py` - Gestor de Datos Singleton
```python
# Patrón Singleton + Caching
class DataManager:
    """
    Gestor centralizado de datos financieros.
    
    Patrones implementados:
    - Singleton: Una sola instancia global
    - Caching: Optimización de acceso a datos
    - Factory Method: Métodos para crear diferentes tipos de datos
    """
    
    _instance = None
    _lock = Lock()  # Thread safety
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
```

**Conceptos demostrados:**
- ✅ **Singleton Pattern**: Una sola instancia para gestionar datos
- ✅ **Thread Safety**: Protección contra condiciones de carrera
- ✅ **Caching**: Almacenamiento eficiente en memoria
- ✅ **Encapsulación**: Datos protegidos con acceso controlado

#### `portfolio.py` - Gestión de Portfolio con Observer
```python
# Patrón Observer + Composition
class Portfolio:
    """
    Gestión de posiciones y capital.
    
    Patrones implementados:
    - Observer: Notifica cambios a observadores
    - Composition: Usa Position y PortfolioEvent como componentes
    - Strategy: Diferentes métodos de gestión de riesgo
    """
    
    def add_observer(self, observer: PortfolioObserver):
        self._observers.append(observer)
    
    def _notify_observers(self, event: PortfolioEvent):
        for observer in self._observers:
            observer.update(event)  # Polimorfismo

class RiskManager(PortfolioObserver):
    """Observador que gestiona riesgo automáticamente"""
    
    def update(self, event: PortfolioEvent):
        if event.event_type == "position_opened":
            self._check_position_risk(event.data)
```

**Conceptos demostrados:**
- ✅ **Observer Pattern**: Desacoplamiento entre portfolio y gestores
- ✅ **Composition**: Portfolio compuesto de Position, Event, etc.
- ✅ **Single Responsibility**: Cada clase tiene una responsabilidad
- ✅ **Open/Closed**: Abierto para extensión, cerrado para modificación

### 🎯 `strategies/` - Estrategias de Trading

Implementaciones específicas de estrategias que extienden `BaseStrategy`.

#### `mean_reversion.py` - Estrategia de Reversión a la Media
```python
# Herencia + Composition + Strategy Pattern
class MeanReversionStrategy(BaseStrategy):
    """
    Estrategia de reversión a la media con múltiples enfoques.
    
    Patrones implementados:
    - Herencia: Extiende BaseStrategy
    - Composition: Usa indicadores como componentes
    - Strategy: Diferentes enfoques ("basic", "enhanced", "dual")
    """
    
    def __init__(self, **kwargs):
        super().__init__(name, parameters)
        
        # Composition: Delegar responsabilidades
        self._signal_generator = MeanReversionSignalGenerator(...)
        self._distance_calculator = NormalizedDistance(...)
    
    def generate_signals(self, data):  # Implementa método abstracto
        approach = self.get_parameter("approach")
        
        if approach == "basic":
            return self._generate_basic_signals(data)
        elif approach == "enhanced":
            return self._generate_enhanced_signals(data)
        # Strategy Pattern: Diferentes algoritmos intercambiables
```

**Conceptos demostrados:**
- ✅ **Herencia**: Extiende funcionalidad de BaseStrategy
- ✅ **Composition**: Usa componentes especializados
- ✅ **Strategy Pattern**: Algoritmos intercambiables
- ✅ **Template Method**: Sigue flujo definido en clase base

### 📊 `indicators/` - Indicadores Técnicos Modulares

Sistema modular de indicadores técnicos organizados por categorías.

#### Estructura Modular
```python
# Jerarquía de clases con herencia
class MovingAverageBase(ABC):  # Clase base abstracta
    @abstractmethod
    def calculate(self, data): pass

class SimpleMovingAverage(MovingAverageBase):  # Implementación específica
    def calculate(self, data):
        return data.rolling(window=self._window).mean()

# Factory Pattern para crear indicadores
class MovingAverageFactory:
    @classmethod
    def create(cls, ma_type: str, window: int):
        if ma_type == "SMA":
            return SimpleMovingAverage(window)
        elif ma_type == "EMA":
            return ExponentialMovingAverage(window)
```

**Organización por categorías:**

- **`moving_averages.py`**: SMA, EMA, WMA, Adaptive MA
- **`statistical.py`**: Z-Score, Bollinger Bands, Percentiles
- **`momentum.py`**: RSI, ROC, Stochastic, MACD

**Conceptos demostrados:**
- ✅ **Single Responsibility**: Cada indicador una responsabilidad
- ✅ **Factory Pattern**: Creación centralizada de indicadores
- ✅ **Herencia**: Jerarquía de clases con funcionalidad común
- ✅ **Polimorfismo**: Interfaz común, comportamiento específico

### 🛠️ `utils/` - Utilidades y Configuración

Funciones y clases de utilidad general.

#### `config.py` - Configuración Centralizada
```python
# Singleton + Configuration Pattern
class Config:
    """
    Configuración centralizada del sistema.
    
    Patrones implementados:
    - Singleton: Una sola instancia de configuración
    - Configuration Pattern: Centralización de parámetros
    """
    
    def get(self, path: str, default=None):
        """Acceso con notación de puntos: 'data.default_symbol'"""
        keys = path.split('.')
        current = self._config
        for key in keys:
            current = current[key]
        return current
```

#### `data_loader.py` - Utilidades de Datos
```python
# Funciones de utilidad + Factory Pattern
def standardize(X):
    """Estandarización Z-score (migrado desde tools)"""
    mu = X.mean(axis=0)
    std = X.std(axis=0)
    return (X - mu) / std

class DataLoader:
    """Alternativa OOP a funciones individuales"""
    
    def load_multiple(self, symbols: list, timeframe: str):
        """Cargar múltiples símbolos eficientemente"""
        return {symbol: self.load(symbol, timeframe) for symbol in symbols}
```

## 🎨 Patrones de Diseño Implementados

### 1. **Creacionales**
- **🏭 Singleton**: `DataManager`, `Config` - Una sola instancia global
- **🏗️ Factory Method**: `MovingAverageFactory` - Creación de indicadores
- **🔧 Builder**: `MeanReversionStrategy` - Construcción compleja de estrategias

### 2. **Estructurales**  
- **🧩 Composition**: `Portfolio` usa `Position`, `PortfolioEvent`
- **🎭 Adapter**: Adaptación entre diferentes fuentes de datos
- **🎯 Facade**: Interfaces simplificadas para sistemas complejos

### 3. **Comportamentales**
- **👁️ Observer**: `Portfolio` ↔ `RiskManager` - Notificación de eventos
- **🎪 Strategy**: Diferentes enfoques de mean reversion intercambiables
- **📋 Template Method**: `BaseStrategy.run()` - Flujo común, detalles específicos
- **🎯 Command**: Encapsulación de operaciones de trading

## 🔄 Flujo de Datos

```mermaid
graph TD
    A[DataManager] -->|Singleton| B[load_forex_data]
    B --> C[MeanReversionStrategy]
    C -->|Template Method| D[generate_signals]
    D -->|Composition| E[Indicators]
    E --> F[Signals]
    F --> G[Portfolio]
    G -->|Observer| H[RiskManager]
    H -->|Notification| I[Risk Analysis]
```

## 🧪 Principios SOLID Aplicados

### **S - Single Responsibility**
- ✅ `DataManager`: Solo gestiona datos
- ✅ `RiskManager`: Solo gestiona riesgo  
- ✅ `SimpleMovingAverage`: Solo calcula SMA

### **O - Open/Closed**
- ✅ `BaseStrategy`: Abierta para extensión (nuevas estrategias)
- ✅ `PortfolioObserver`: Cerrada para modificación

### **L - Liskov Substitution**
- ✅ Cualquier `MovingAverageBase` puede ser sustituida por `SimpleMovingAverage`
- ✅ Cualquier `BaseStrategy` puede ser sustituida por `MeanReversionStrategy`

### **I - Interface Segregation**
- ✅ `PortfolioObserver`: Interfaz específica para observadores
- ✅ `MovingAverageBase`: Interfaz específica para medias móviles

### **D - Dependency Inversion**
- ✅ `MeanReversionStrategy` depende de abstracciones, no implementaciones
- ✅ `Portfolio` usa `PortfolioObserver` abstracto, no implementaciones concretas

## 🚀 Extensibilidad

### Añadir Nueva Estrategia
```python
class MyCustomStrategy(BaseStrategy):
    """Nueva estrategia siguiendo el patrón establecido"""
    
    def generate_signals(self, data):
        # Tu lógica específica aquí
        return signals
```

### Añadir Nuevo Indicador
```python
class MyCustomIndicator(StatisticalIndicatorBase):
    """Nuevo indicador siguiendo la jerarquía"""
    
    def calculate(self, data):
        # Tu cálculo específico aquí
        return result
```

### Añadir Observador de Portfolio
```python
class MyPortfolioObserver(PortfolioObserver):
    """Nuevo observador para el portfolio"""
    
    def update(self, event):
        # Tu lógica de reacción aquí
        pass
```

## 📚 Recursos de Aprendizaje

### Libros Recomendados
- **"Design Patterns: Elements of Reusable Object-Oriented Software"** - Gang of Four
- **"Clean Code"** - Robert C. Martin
- **"Effective Python"** - Brett Slatkin

### Patrones Implementados
- [Singleton Pattern](https://refactoring.guru/design-patterns/singleton)
- [Observer Pattern](https://refactoring.guru/design-patterns/observer)  
- [Strategy Pattern](https://refactoring.guru/design-patterns/strategy)
- [Template Method](https://refactoring.guru/design-patterns/template-method)

---

> **💡 Nota Educativa**: Este código está diseñado para ser **legible y educativo**. Cada patrón y principio está implementado de forma clara para facilitar el aprendizaje de POO y patrones de diseño aplicados a sistemas financieros.
