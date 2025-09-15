"""
Ejemplo básico de uso del sistema de trading modular

Este ejemplo demuestra:
1. Cómo usar la nueva arquitectura orientada a objetos
2. Carga de datos con DataManager (Singleton)
3. Configuración y ejecución de estrategia
4. Análisis básico de resultados

Para ejecutar:
    python examples/basic_usage_example.py
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path para importar módulos
root_dir = Path(__file__).parent.parent
sys.path.append(str(root_dir))

from src.core.data_manager import DataManager
from src.strategies.mean_reversion import MeanReversionStrategy
import pandas as pd
import logging

# Configurar logging para ver el proceso
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    """
    Función principal que demuestra el uso del sistema
    """
    print("Ejemplo de uso del sistema de trading modular")
    print("=" * 50)
    
    # 1. Crear instancia del DataManager (Singleton Pattern)
    print("\n1. Cargando datos...")
    data_manager = DataManager()
    
    # Verificar que es realmente singleton
    data_manager2 = DataManager()
    print(f"¿Misma instancia? {data_manager is data_manager2}")  # True
    
    # 2. Cargar datos de FOREX
    try:
        data = data_manager.load_forex_data(
            symbol="GBPNZD",
            timeframe="H4",
            start_date="2020-01-01",
            end_date="2024-01-01"
        )
        print(f"Datos cargados: {len(data)} registros")
        print(f"   Rango: {data.index.min()} a {data.index.max()}")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("   Asegúrate de tener los datos en: data/GBPNZD/GBPNZD-H4.csv")
        return
    
    # 3. Crear y configurar estrategia
    print("\n2. Configurando estrategia...")
    
    # Ejemplo con enfoque básico
    strategy_basic = MeanReversionStrategy(
        name="MeanReversion_Basic",
        short_window=25,
        long_window=150,
        z_threshold=2.0,
        approach="basic"
    )
    
    # Ejemplo con enfoque mejorado (con filtro ROC)
    strategy_enhanced = MeanReversionStrategy(
        name="MeanReversion_Enhanced",
        short_window=25,
        long_window=150,
        z_threshold=1.8,  # Umbral más bajo para más señales
        rolling_window=100,
        use_roc_filter=True,
        roc_periods=3,
        roc_threshold=0.5,
        approach="enhanced"
    )
    
    print(f"Estrategias creadas:")
    print(f"   - {strategy_basic}")
    print(f"   - {strategy_enhanced}")
    
    # 4. Ejecutar estrategias
    print("\n3. Ejecutando estrategias...")
    
    # Ejecutar estrategia básica
    signals_basic = strategy_basic.run(data)
    print(f"Estrategia básica: {len(signals_basic)} señales generadas")
    
    # Ejecutar estrategia mejorada
    signals_enhanced = strategy_enhanced.run(data)
    print(f"Estrategia mejorada: {len(signals_enhanced)} señales generadas")
    
    # 5. Análisis de resultados
    print("\n4. Análisis de resultados...")
    
    def analyze_signals(signals, strategy_name):
        """Función auxiliar para analizar señales"""
        if not signals:
            print(f"   {strategy_name}: No hay señales para analizar")
            return
        
        buy_signals = [s for s in signals if s.action == "BUY"]
        sell_signals = [s for s in signals if s.action == "SELL"]
        
        avg_strength = sum(s.strength for s in signals) / len(signals)
        
        print(f"   {strategy_name}:")
        print(f"     - Total señales: {len(signals)}")
        print(f"     - Compras: {len(buy_signals)}")
        print(f"     - Ventas: {len(sell_signals)}")
        print(f"     - Fuerza promedio: {avg_strength:.3f}")
        
        # Mostrar algunas señales de ejemplo
        print(f"     - Primeras 3 señales:")
        for i, signal in enumerate(signals[:3]):
            print(f"       {i+1}. {signal.timestamp.strftime('%Y-%m-%d %H:%M')} "
                  f"- {signal.action} @ {signal.price:.5f} "
                  f"(fuerza: {signal.strength:.3f})")
    
    analyze_signals(signals_basic, "Básica")
    analyze_signals(signals_enhanced, "Mejorada")
    
    # 6. Demostrar acceso a indicadores
    print("\n5. Indicadores calculados...")
    
    available_indicators = strategy_enhanced.get_available_indicators()
    print(f"   Indicadores disponibles: {available_indicators}")
    
    # Obtener valores de Z-score
    z_scores = strategy_enhanced.get_indicator_values('z_score_price_sma')
    if z_scores is not None:
        print(f"   Z-score estadísticas:")
        print(f"     - Media: {z_scores.mean():.3f}")
        print(f"     - Desv. estándar: {z_scores.std():.3f}")
        print(f"     - Mínimo: {z_scores.min():.3f}")
        print(f"     - Máximo: {z_scores.max():.3f}")
    
    # 7. Información del DataManager
    print("\n6. Información del sistema...")
    
    data_info = data_manager.get_data_info("GBPNZD", "H4")
    print(f"   Información del dataset:")
    print(f"     - Registros: {data_info['total_records']}")
    print(f"     - Rango de fechas: {data_info['date_range']['start']} a {data_info['date_range']['end']}")
    print(f"     - Rango de precios: {data_info['price_range']['min']:.5f} - {data_info['price_range']['max']:.5f}")
    
    cache_info = data_manager.get_cache_info()
    print(f"   Información de caché:")
    print(f"     - Datasets en caché: {cache_info['cached_datasets']}")
    print(f"     - Uso de memoria: {cache_info['memory_usage_mb']:.2f} MB")
    
    # 8. Ejemplo de visualización (opcional)
    print("\n7. Visualización...")
    try:
        # Intentar crear gráfico si matplotlib está disponible
        print("   Generando gráfico de la estrategia mejorada...")
        strategy_enhanced.plot_indicators(data, figsize=(14, 10))
        print("   Gráfico generado exitosamente")
    except Exception as e:
        print(f"   No se pudo generar gráfico: {e}")
        print("   (Instala matplotlib con: pip install matplotlib)")
    
    print("\nEjemplo completado exitosamente!")
    print("\nPróximos pasos sugeridos:")
    print("   1. Experimentar con diferentes parámetros")
    print("   2. Implementar backtesting para evaluar performance")
    print("   3. Añadir más indicadores y filtros")
    print("   4. Desarrollar estrategias personalizadas")
    
    # 9. Limpiar recursos
    data_manager.clear_cache()
    print("\nCaché limpiada")


if __name__ == "__main__":
    main()
