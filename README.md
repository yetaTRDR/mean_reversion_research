# 📈 Mean Reversion Trading Research

> **Un proyecto educativo de trading algorítmico enfocado en estrategias de reversión a la media con implementación modular y orientada a objetos.**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Code Style](https://img.shields.io/badge/Code%20Style-PEP8-black.svg)](https://www.python.org/dev/peps/pep-0008/)

## 🎯 Objetivo del Proyecto

Este proyecto tiene como objetivo **educar y demostrar** cómo construir un sistema de trading algorítmico profesional, aplicando:

- **🧠 Principios de Programación Orientada a Objetos (POO)**
- **🏗️ Patrones de Diseño** (Strategy, Observer, Factory)
- **📊 Análisis Cuantitativo** con técnicas estadísticas
- **🤖 Machine Learning** aplicado a finanzas
- **🔧 Arquitectura Modular** y mantenible

## 🏛️ Arquitectura del Sistema

```
mean_reversion_research/
├── 📁 src/                          # Código fuente principal
│   ├── 📁 core/                     # Clases base y abstracciones
│   │   ├── base_strategy.py         # Clase abstracta para estrategias
│   │   ├── data_manager.py          # Gestión de datos OHLCV
│   │   └── portfolio.py             # Gestión de posiciones
│   ├── 📁 strategies/               # Implementaciones de estrategias
│   │   ├── mean_reversion.py        # Estrategia principal
│   │   └── ml_enhanced.py           # Versión con ML
│   ├── 📁 indicators/               # Indicadores técnicos
│   │   ├── moving_averages.py       # SMAs, EMAs, etc.
│   │   ├── statistical.py          # Z-score, Bollinger, etc.
│   │   └── momentum.py              # RSI, ROC, Stochastic
│   ├── 📁 backtesting/              # Motor de backtesting
│   │   ├── engine.py                # Motor principal
│   │   ├── metrics.py               # Métricas de performance
│   │   └── visualizer.py            # Gráficos y reportes
│   └── 📁 utils/                    # Utilidades generales
│       ├── data_loader.py           # Carga de datos
│       ├── logger.py                # Sistema de logging
│       └── config.py                # Configuración
├── 📁 data/                         # Datos históricos
├── 📁 notebooks/                    # Jupyter notebooks educativos
├── 📁 tests/                        # Tests unitarios
├── 📁 docs/                         # Documentación detallada
└── 📁 examples/                     # Ejemplos de uso
```

## 🚀 Inicio Rápido

### Instalación Automática

```bash
# Clonar el repositorio
git clone https://github.com/tu-usuario/mean_reversion_research.git
cd mean_reversion_research

# Configuración automática (recomendado)
python setup.py

# O configuración manual:
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Uso Básico

```python
from src.strategies.mean_reversion import MeanReversionStrategy
from src.core.data_manager import DataManager
from src.core.portfolio import Portfolio, RiskManager

# 1. Cargar datos (Singleton Pattern)
data_manager = DataManager()
data = data_manager.load_forex_data("GBPNZD", "H4")

# 2. Configurar estrategia (Strategy Pattern)
strategy = MeanReversionStrategy(
    name="MeanReversion_Enhanced",
    short_window=25,
    long_window=150,
    z_threshold=1.8,
    approach="enhanced"  # "basic", "enhanced", "dual"
)

# 3. Crear portfolio con gestión de riesgo (Observer Pattern)
portfolio = Portfolio(initial_capital=10000)
risk_manager = RiskManager(max_risk_per_trade=0.02)
portfolio.add_observer(risk_manager)

# 4. Ejecutar estrategia
signals = strategy.run(data)
print(f"Señales generadas: {len(signals)}")

# 5. Analizar indicadores
z_scores = strategy.get_indicator_values('z_score_price_sma')
print(f"Z-score promedio: {z_scores.mean():.3f}")
```

### Ejemplo Completo

```bash
# Ejecutar ejemplo interactivo
python examples/basic_usage_example.py

# O usar Jupyter notebooks
jupyter lab notebooks/

# Usar script de tareas para comandos comunes
python tasks.py help        # Ver comandos disponibles
python tasks.py setup       # Configuración automática
python tasks.py example     # Ejecutar ejemplo básico
python tasks.py validate    # Validar archivos de datos
```

### 📖 Documentación Técnica

- **[📁 Estructura del Código Fuente](src/README.md)** - Documentación detallada de la arquitectura, patrones de diseño y principios OOP implementados
- **[📓 Notebooks Educativos](notebooks/)** - Tutoriales interactivos paso a paso
- **[🔧 Ejemplos de Uso](examples/)** - Casos de uso prácticos y demostraciones

## 📚 Conceptos Educativos Implementados

### 🧠 Programación Orientada a Objetos

#### 1. **Encapsulación**
```python
class MeanReversionStrategy(BaseStrategy):
    def __init__(self, short_window: int, long_window: int):
        self._short_window = short_window  # Atributo privado
        self._long_window = long_window
        self._signals = []
    
    @property
    def signals(self) -> List[Signal]:
        """Getter para acceder a las señales de forma controlada"""
        return self._signals.copy()  # Devuelve copia para evitar modificaciones
```

#### 2. **Herencia**
```python
class BaseStrategy(ABC):
    """Clase abstracta que define la interfaz común para todas las estrategias"""
    
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """Método que debe implementar cada estrategia"""
        pass

class MeanReversionStrategy(BaseStrategy):
    """Implementación concreta de la estrategia de reversión a la media"""
    
    def generate_signals(self, data: pd.DataFrame) -> List[Signal]:
        # Implementación específica
        return self._calculate_mean_reversion_signals(data)
```

#### 3. **Polimorfismo**
```python
def run_strategy(strategy: BaseStrategy, data: pd.DataFrame):
    """Función que puede trabajar con cualquier estrategia"""
    signals = strategy.generate_signals(data)  # Comportamiento polimórfico
    return signals

# Uso con diferentes estrategias
mean_rev_strategy = MeanReversionStrategy(25, 150)
ml_strategy = MLEnhancedStrategy(model_path="model.pkl")

# Ambas funcionan igual desde el punto de vista del cliente
signals1 = run_strategy(mean_rev_strategy, data)
signals2 = run_strategy(ml_strategy, data)
```

### 🏗️ Patrones de Diseño

#### 1. **Strategy Pattern**
```python
class TradingContext:
    def __init__(self, strategy: BaseStrategy):
        self._strategy = strategy
    
    def set_strategy(self, strategy: BaseStrategy):
        """Cambiar estrategia en tiempo de ejecución"""
        self._strategy = strategy
    
    def execute(self, data: pd.DataFrame):
        return self._strategy.generate_signals(data)
```

#### 2. **Observer Pattern**
```python
class PortfolioObserver(ABC):
    @abstractmethod
    def update(self, event: TradingEvent):
        pass

class Portfolio:
    def __init__(self):
        self._observers: List[PortfolioObserver] = []
    
    def add_observer(self, observer: PortfolioObserver):
        self._observers.append(observer)
    
    def _notify_observers(self, event: TradingEvent):
        for observer in self._observers:
            observer.update(event)
```

#### 3. **Factory Pattern**
```python
class IndicatorFactory:
    @staticmethod
    def create_indicator(indicator_type: str, **kwargs):
        if indicator_type == "SMA":
            return SimpleMovingAverage(**kwargs)
        elif indicator_type == "RSI":
            return RelativeStrengthIndex(**kwargs)
        else:
            raise ValueError(f"Indicator {indicator_type} not supported")
```

## 📊 Estrategia de Mean Reversion

### Fundamento Teórico

La **reversión a la media** se basa en la hipótesis de que los precios tienden a volver a su valor promedio histórico:

```
Z-Score = (Precio_actual - Media_móvil) / Desviación_estándar

Señal_Compra = Z-Score < -2.0   # Precio muy bajo, probable rebote
Señal_Venta = Z-Score > +2.0    # Precio muy alto, probable caída
```

### Implementación Modular

```python
class MeanReversionIndicators:
    """Encapsula todos los cálculos de indicadores"""
    
    def calculate_z_score(self, prices: pd.Series, window: int) -> pd.Series:
        rolling_mean = prices.rolling(window).mean()
        rolling_std = prices.rolling(window).std()
        return (prices - rolling_mean) / rolling_std

class MeanReversionSignals:
    """Encapsula la lógica de generación de señales"""
    
    def __init__(self, z_threshold: float = 2.0):
        self.z_threshold = z_threshold
    
    def generate_signals(self, z_scores: pd.Series) -> List[Signal]:
        signals = []
        for timestamp, z_score in z_scores.items():
            if z_score > self.z_threshold:
                signals.append(Signal(timestamp, "SELL", abs(z_score)))
            elif z_score < -self.z_threshold:
                signals.append(Signal(timestamp, "BUY", abs(z_score)))
        return signals
```

## 🧪 Testing y Calidad

### Tests Unitarios
```python
# tests/test_mean_reversion.py
import unittest
from src.strategies.mean_reversion import MeanReversionStrategy

class TestMeanReversionStrategy(unittest.TestCase):
    def setUp(self):
        self.strategy = MeanReversionStrategy(short_window=10, long_window=20)
    
    def test_signal_generation(self):
        # Test con datos conocidos
        mock_data = self.create_mock_data()
        signals = self.strategy.generate_signals(mock_data)
        
        self.assertGreater(len(signals), 0)
        self.assertIsInstance(signals[0], Signal)
```

### Métricas de Performance
```python
class PerformanceMetrics:
    def __init__(self, returns: pd.Series):
        self.returns = returns
    
    @property
    def total_return(self) -> float:
        return (1 + self.returns).prod() - 1
    
    @property
    def sharpe_ratio(self) -> float:
        return self.returns.mean() / self.returns.std() * np.sqrt(252)
    
    @property
    def max_drawdown(self) -> float:
        cumulative = (1 + self.returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        return drawdown.min()
```

## 🔬 Notebooks Educativos

### 1. `01_introduction_to_mean_reversion.ipynb`
- Conceptos básicos de reversión a la media
- Análisis estadístico de series temporales
- Visualización de patrones de mercado

### 2. `02_oop_design_patterns.ipynb`
- Implementación paso a paso de patrones de diseño
- Refactoring de código procedural a OOP
- Ejemplos prácticos con datos reales

### 3. `03_backtesting_framework.ipynb`
- Construcción del motor de backtesting
- Métricas de evaluación
- Análisis de resultados

### 4. `04_machine_learning_enhancement.ipynb`
- Integración de ML con estrategias tradicionales
- Feature engineering para trading
- Validación y overfitting

## 🛠️ Herramientas de Desarrollo

### Configuración del Entorno
```bash
# Instalar herramientas de desarrollo
pip install black flake8 mypy pytest

# Formatear código
black src/

# Linting
flake8 src/

# Type checking
mypy src/

# Ejecutar tests
pytest tests/
```

### Pre-commit Hooks
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 22.3.0
    hooks:
      - id: black
  - repo: https://github.com/pycqa/flake8
    rev: 4.0.1
    hooks:
      - id: flake8
```

## 📈 Roadmap de Desarrollo

### ✅ Fase 1: Fundamentos (Completado)
- [x] Estructura básica del proyecto
- [x] Análisis exploratorio en notebooks
- [x] Implementación inicial de mean reversion

### ✅ Fase 2: Modularización (Completado)
- [x] Refactoring a arquitectura OOP profesional
- [x] Implementación de patrones de diseño (Singleton, Observer, Strategy, Template Method)
- [x] Eliminación de código duplicado y redundancias
- [x] Sistema de indicadores técnicos modular
- [x] Gestión de portfolio con Observer Pattern
- [x] Configuración centralizada con Singleton
- [x] Documentación detallada y ejemplos educativos

### 🔄 Fase 3: Testing y Calidad (En Progreso)
- [ ] Tests unitarios completos
- [ ] Motor de backtesting robusto
- [ ] Métricas de performance avanzadas
- [ ] Validación de estrategias

### 🚀 Fase 4: Automatización
- [ ] Integración con APIs de brokers
- [ ] Sistema de monitoreo en tiempo real
- [ ] Dashboard web interactivo
- [ ] Alertas y notificaciones

### 🧠 Fase 5: Machine Learning
- [ ] Feature engineering avanzado
- [ ] Modelos de predicción
- [ ] Optimización de hiperparámetros
- [ ] Ensemble methods

## 🤝 Contribuciones

Este proyecto está diseñado para ser **educativo y colaborativo**. Las contribuciones son bienvenidas:

1. **Fork** el repositorio
2. Crea una **rama feature** (`git checkout -b feature/nueva-funcionalidad`)
3. **Commit** tus cambios (`git commit -am 'Añadir nueva funcionalidad'`)
4. **Push** a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un **Pull Request**

### Guías de Contribución
- Seguir PEP8 para el estilo de código
- Incluir tests para nuevas funcionalidades
- Documentar clases y métodos con docstrings
- Mantener la filosofía educativa del proyecto

## 📝 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 📚 Recursos Adicionales

### Libros Recomendados
- "Advances in Financial Machine Learning" - Marcos López de Prado
- "Quantitative Trading" - Ernest Chan
- "Python for Finance" - Yves Hilpisch

### Papers Académicos
- "Mean Reversion in Stock Prices" - Poterba & Summers (1988)
- "Statistical Arbitrage in the U.S. Equities Market" - Avellaneda & Lee (2010)

### Cursos Online
- [Quantitative Finance en Coursera](https://www.coursera.org/specializations/quantitative-finance)
- [Algorithmic Trading en edX](https://www.edx.org/course/algorithmic-trading)

---

> **💡 Nota**: Este proyecto es únicamente para fines educativos. El trading algorítmico conlleva riesgos significativos y no se debe considerar como asesoramiento financiero.

**¿Preguntas o sugerencias?** Abre un [issue](https://github.com/tu-usuario/mean_reversion_research/issues) o contacta al equipo de desarrollo.