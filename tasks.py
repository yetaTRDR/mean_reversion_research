#!/usr/bin/env python3
"""
Script de tareas para Mean Reversion Research
Automatiza tareas comunes de desarrollo de forma simple.

Uso: python tasks.py <comando>
"""

import sys
import os
import subprocess
import shutil
from pathlib import Path


def print_colored(message, color="blue"):
    """Imprimir mensaje con color (compatible con Windows)"""
    colors = {
        "blue": "\033[36m",
        "green": "\033[32m", 
        "yellow": "\033[33m",
        "red": "\033[31m",
        "reset": "\033[0m"
    }
    
    # En Windows, intentar usar colorama si está disponible
    try:
        import colorama
        colorama.init()
    except ImportError:
        pass
    
    print(f"{colors.get(color, '')}{message}{colors['reset']}")


def run_command(cmd, description="Ejecutando comando"):
    """Ejecutar comando del sistema"""
    print_colored(f">> {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print_colored("EXITO", "green")
            if result.stdout.strip():
                print(result.stdout.strip())
        else:
            print_colored("ERROR", "red")
            if result.stderr.strip():
                print(result.stderr.strip())
        return result.returncode == 0
    except Exception as e:
        print_colored(f"ERROR: {e}", "red")
        return False


def show_help():
    """Mostrar ayuda de comandos disponibles"""
    print_colored("Mean Reversion Research - Tareas Disponibles:", "blue")
    print()
    commands = {
        "setup": "Configuración inicial del proyecto",
        "install": "Instalar dependencias",
        "example": "Ejecutar ejemplo básico", 
        "notebook": "Iniciar Jupyter Lab",
        "clean": "Limpiar archivos temporales",
        "info": "Información del proyecto",
        "validate": "Validar archivos de datos",
        "help": "Mostrar esta ayuda"
    }
    
    for cmd, desc in commands.items():
        print_colored(f"  {cmd:<12}", "green")
        print(f"    {desc}")
    
    print()
    print_colored("Uso: python tasks.py <comando>", "yellow")


def setup():
    """Configuración inicial del proyecto"""
    print_colored("Configurando proyecto...", "blue")
    
    # Crear directorios necesarios
    dirs = ["logs", "plots", "exports"]
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"Directorio {dir_name}/ creado")
    
    # Instalar dependencias
    if run_command("pip install -r requirements.txt", "Instalando dependencias"):
        print_colored("Proyecto configurado correctamente", "green")
    else:
        print_colored("Configuración completada con advertencias", "yellow")


def install():
    """Instalar dependencias"""
    run_command("pip install -r requirements.txt", "Instalando dependencias")


def run_example():
    """Ejecutar ejemplo básico"""
    if Path("examples/basic_usage_example.py").exists():
        run_command("python examples/basic_usage_example.py", "Ejecutando ejemplo básico")
    else:
        print_colored("Archivo de ejemplo no encontrado", "red")


def run_notebook():
    """Iniciar Jupyter Lab"""
    print_colored("Iniciando Jupyter Lab...", "blue")
    print_colored("Presiona Ctrl+C para detener", "yellow")
    
    try:
        subprocess.run("jupyter lab notebooks/", shell=True)
    except KeyboardInterrupt:
        print_colored("\nJupyter Lab detenido", "yellow")


def clean():
    """Limpiar archivos temporales"""
    print_colored("Limpiando archivos temporales...", "blue")
    
    cleaned = 0
    
    # Limpiar archivos .pyc
    for pyc_file in Path(".").rglob("*.pyc"):
        pyc_file.unlink()
        cleaned += 1
    
    # Limpiar directorios __pycache__
    for pycache_dir in Path(".").rglob("__pycache__"):
        shutil.rmtree(pycache_dir)
        cleaned += 1
    
    # Limpiar otros archivos temporales
    temp_items = [".pytest_cache", "htmlcov", ".coverage", "*.egg-info"]
    for item in temp_items:
        for path in Path(".").glob(item):
            if path.is_file():
                path.unlink()
                cleaned += 1
            elif path.is_dir():
                shutil.rmtree(path)
                cleaned += 1
    
    print_colored(f"{cleaned} elementos limpiados", "green")


def show_info():
    """Mostrar información del proyecto"""
    print_colored("Información del Proyecto:", "blue")
    print(f"  Nombre: Mean Reversion Research")
    print(f"  Versión: 1.0.0")
    
    # Versión de Python
    try:
        python_version = subprocess.run([sys.executable, "--version"], 
                                      capture_output=True, text=True)
        print(f"  Python: {python_version.stdout.strip()}")
    except:
        print(f"  Python: {sys.version}")
    
    print(f"  Directorio: {Path.cwd()}")
    
    # Contar archivos Python
    py_files = len(list(Path("src").rglob("*.py")))
    print(f"  Archivos Python: {py_files}")
    
    # Estado del entorno virtual
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print_colored("  Entorno virtual: Activo", "green")
    else:
        print_colored("  Entorno virtual: No detectado", "yellow")


def validate_data():
    """Validar archivos de datos"""
    print_colored("Validando archivos de datos...", "blue")
    
    data_files = [
        "data/GBPNZD/GBPNZD-H1.csv",
        "data/GBPNZD/GBPNZD-H4.csv"
    ]
    
    found = 0
    for file_path in data_files:
        if Path(file_path).exists():
            print_colored(f"  {file_path} encontrado", "green")
            found += 1
        else:
            print_colored(f"  {file_path} no encontrado", "red")
    
    if found == len(data_files):
        print_colored("Todos los archivos de datos están presentes", "green")
    else:
        print_colored(f"{found}/{len(data_files)} archivos encontrados", "yellow")


def main():
    """Función principal"""
    if len(sys.argv) < 2:
        show_help()
        return
    
    command = sys.argv[1].lower()
    
    commands = {
        "setup": setup,
        "install": install,
        "example": run_example,
        "notebook": run_notebook,
        "clean": clean,
        "info": show_info,
        "validate": validate_data,
        "help": show_help
    }
    
    if command in commands:
        commands[command]()
    else:
        print_colored(f"Comando no reconocido: {command}", "red")
        print()
        show_help()


if __name__ == "__main__":
    main()