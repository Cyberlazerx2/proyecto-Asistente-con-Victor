#!/usr/bin/env python3
"""
Script para crear el instalador ejecutable - VERSIÓN CORREGIDA
"""
import os
import sys
import subprocess
import platform
from pathlib import Path

def check_pyinstaller():
    """Verifica si PyInstaller está instalado"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "show", "pyinstaller"], 
                            stdout=subprocess.DEVNULL, 
                            stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def install_pyinstaller():
    """Instala PyInstaller"""
    print("📦 Instalando PyInstaller...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def create_executable():
    """Crea el ejecutable del instalador"""
    print("🔨 Creando instalador ejecutable...")
    
    # Comando de PyInstaller (CORREGIDO - sin icono si no existe)
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=Instalador_Chatbot_Seleccion",
        "--onefile",
        "--windowed",
        "--add-data=instalador_chatbot.py;.",
        "instalador_chatbot.py"
    ]
    
    # Solo agregar icono si existe
    if Path("chatbot_icon.ico").exists():
        cmd.insert(-1, "--icon=chatbot_icon.ico")
    
    try:
        subprocess.check_call(cmd)
        print("✅ Instalador creado exitosamente!")
        
        system = platform.system()
        if system == "Windows":
            exe_name = "Instalador_Chatbot_Seleccion.exe"
        elif system == "Linux":
            exe_name = "Instalador_Chatbot_Seleccion"
        else:  # macOS
            exe_name = "Instalador_Chatbot_Seleccion"
            
        print(f"📁 Archivo: dist/{exe_name}")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creando el instalador: {e}")
        print("💡 Solución: Asegúrate de que el archivo instalador_chatbot.py esté en el mismo directorio")

def main():
    print("🚀 CREADOR DE INSTALADOR - CHATBOT DE SELECCIÓN")
    print("=" * 50)
    
    # Verificar que el archivo principal existe
    if not Path("instalador_chatbot.py").exists():
        print("❌ Error: No se encuentra instalador_chatbot.py")
        print("💡 Asegúrate de que esté en el mismo directorio")
        return
    
    # Verificar PyInstaller
    if not check_pyinstaller():
        print("PyInstaller no encontrado. Instalando...")
        install_pyinstaller()
    
    # Crear ejecutable
    create_executable()
    
    print("\n🎉 ¡Proceso completado!")
    print("\n📋 Archivos generados:")
    print("   • dist/Instalador_Chatbot_Seleccion.exe (Windows)")
    print("   • build/ (Archivos temporales)")
    print("\n📦 El instalador está listo para distribuir a clientes")

if __name__ == "__main__":
    main()