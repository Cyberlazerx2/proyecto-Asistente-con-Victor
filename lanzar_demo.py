#!/usr/bin/env python3
"""
Lanzador Rápido para Demo con Clientes
"""
import os
import sys
import webbrowser
import threading
import time
from pathlib import Path

def mostrar_banner():
    print("""
    🚀 CHATBOT DE SELECCIÓN - MODO DEMO 🚀
    ═══════════════════════════════════════
    
    Características para demostración:
    
    ✅ Proceso completo de selección
    ✅ Interfaz web moderna
    ✅ Sistema de puntuación automática
    ✅ Base de datos en tiempo real
    ✅ Estadísticas instantáneas
    ✅ Multiplataforma preparada
    
    El sistema se iniciará en:
    🌐 http://localhost:5000
    
    Presiona Ctrl+C para detener la demo
    ═══════════════════════════════════════
    """)

def ejecutar_chatbot():
    """Ejecuta el chatbot en modo demo"""
    try:
        # Buscar el archivo del chatbot
        chatbot_path = None
        for possible_path in [
            "chatbot_seleccion.py",
            "../chatbot_seleccion.py", 
            "dist/chatbot_seleccion.py"
        ]:
            if Path(possible_path).exists():
                chatbot_path = possible_path
                break
        
        if not chatbot_path:
            print("❌ No se encontró el archivo chatbot_seleccion.py")
            return False
        
        # Agregar al path
        sys.path.insert(0, str(Path(chatbot_path).parent))
        
        # Importar y ejecutar
        from chatbot_seleccion import app
        
        print("✅ Chatbot cargado correctamente")
        return app
        
    except Exception as e:
        print(f"❌ Error cargando el chatbot: {e}")
        return False

def abrir_navegador():
    """Abre el navegador automáticamente"""
    time.sleep(3)
    webbrowser.open('http://localhost:5000')
    print("🌐 Navegador abierto automáticamente")

def main():
    # Mostrar banner
    mostrar_banner()
    
    # Ejecutar chatbot
    app = ejecutar_chatbot()
    if not app:
        print("🔧 Solución: Ejecuta primero el instalador completo")
        input("Presiona Enter para salir...")
        return
    
    # Abrir navegador en hilo separado
    browser_thread = threading.Thread(target=abrir_navegador)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Ejecutar servidor
    try:
        print("🎯 Iniciando servidor de demostración...")
        app.run(host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n⏹️  Demo finalizada por el usuario")
    except Exception as e:
        print(f"❌ Error en la demo: {e}")

if __name__ == "__main__":
    main()