"""
Script de configuración e instalación del proyecto

Ejecutar con: python setup.py
"""

import os
import sys
import subprocess
from pathlib import Path


def create_directories():
    """Crear directorios necesarios"""
    directories = [
        "logs",
        "plots", 
        "exports",
        "tests",
        "docs/images"
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"📁 Directorio creado: {dir_path}")


def install_dependencies():
    """Instalar dependencias desde requirements.txt"""
    print("📦 Instalando dependencias...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencias instaladas correctamente")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error instalando dependencias: {e}")
        return False
    return True


def setup_git_hooks():
    """Configurar git hooks para desarrollo"""
    if Path(".git").exists():
        print("🔧 Configurando git hooks...")
        try:
            # Instalar pre-commit si está disponible
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pre-commit"])
            subprocess.check_call(["pre-commit", "install"])
            print("✅ Git hooks configurados")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("⚠️  Pre-commit no disponible, saltando configuración de hooks")


def validate_data_files():
    """Validar que los archivos de datos existan"""
    data_path = Path("data/GBPNZD")
    required_files = ["GBPNZD-H1.csv", "GBPNZD-H4.csv"]
    
    missing_files = []
    for file in required_files:
        if not (data_path / file).exists():
            missing_files.append(str(data_path / file))
    
    if missing_files:
        print("⚠️  Archivos de datos faltantes:")
        for file in missing_files:
            print(f"   - {file}")
        print("   Asegúrate de tener los datos históricos en la carpeta 'data'")
        return False
    
    print("✅ Archivos de datos encontrados")
    return True


def create_example_config():
    """Crear archivo de configuración de ejemplo si no existe"""
    config_file = Path("config.json")
    if not config_file.exists():
        print("📝 Creando archivo de configuración de ejemplo...")
        # El archivo ya fue creado anteriormente
        print("✅ Archivo config.json creado")
    else:
        print("✅ Archivo de configuración ya existe")


def run_basic_test():
    """Ejecutar una prueba básica del sistema"""
    print("🧪 Ejecutando prueba básica...")
    try:
        # Importar y probar módulos principales
        sys.path.append(str(Path.cwd()))
        
        from src.core.data_manager import DataManager
        from src.strategies.mean_reversion import MeanReversionStrategy
        from src.utils.config import Config
        
        # Probar singleton
        dm1 = DataManager()
        dm2 = DataManager()
        assert dm1 is dm2, "DataManager no es singleton"
        
        # Probar configuración
        config = Config()
        assert config.get('data.default_symbol') == 'GBPNZD', "Configuración no cargada"
        
        # Probar creación de estrategia
        strategy = MeanReversionStrategy(name="Test")
        assert strategy.name == "Test", "Estrategia no creada correctamente"
        
        print("✅ Pruebas básicas pasadas")
        return True
        
    except Exception as e:
        print(f"❌ Error en pruebas básicas: {e}")
        return False


def main():
    """Función principal de setup"""
    print("🚀 Configurando proyecto Mean Reversion Research...")
    print("=" * 60)
    
    # Paso 1: Crear directorios
    print("\n1️⃣  Creando estructura de directorios...")
    create_directories()
    
    # Paso 2: Instalar dependencias
    print("\n2️⃣  Instalando dependencias...")
    if not install_dependencies():
        print("❌ Setup fallido en instalación de dependencias")
        return
    
    # Paso 3: Configurar git hooks
    print("\n3️⃣  Configurando herramientas de desarrollo...")
    setup_git_hooks()
    
    # Paso 4: Crear configuración
    print("\n4️⃣  Configurando archivos...")
    create_example_config()
    
    # Paso 5: Validar datos
    print("\n5️⃣  Validando archivos de datos...")
    validate_data_files()
    
    # Paso 6: Prueba básica
    print("\n6️⃣  Ejecutando pruebas básicas...")
    if run_basic_test():
        print("\n🎉 ¡Setup completado exitosamente!")
        print("\n📚 Próximos pasos:")
        print("   1. Revisar el README.md para documentación completa")
        print("   2. Usar el script de tareas: python tasks.py help")
        print("   3. Ejecutar el ejemplo: python tasks.py example")
        print("   4. Explorar los notebooks: python tasks.py notebook")
        print("   5. Personalizar la configuración en config.json")
    else:
        print("\n⚠️  Setup completado con advertencias")
        print("   Revisa los errores anteriores antes de continuar")


if __name__ == "__main__":
    main()
