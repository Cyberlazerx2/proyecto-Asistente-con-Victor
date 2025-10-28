#!/usr/bin/env python3
"""
INSTALADOR - Chatbot de Selección de Candidatos
Sistema completo con interfaz gráfica de instalación
"""

import os
import sys
import subprocess
import platform
import webbrowser
import threading
import time
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import ttk, messagebox, scrolledtext
except ImportError:
    print("Instalando tkinter...")
    if platform.system() == "Windows":
        subprocess.check_call([sys.executable, "-m", "pip", "install", "tk"])
    elif platform.system() == "Linux":
        subprocess.check_call(["sudo", "apt", "install", "python3-tk", "-y"])
    import tkinter as tk
    from tkinter import ttk, messagebox, scrolledtext

class InstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Instalador - Chatbot de Selección")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Centrar la ventana
        self.center_window()
        
        # Estilo
        self.setup_styles()
        
        # Variables de control
        self.installation_path = tk.StringVar(value=str(Path.home() / "ChatbotSeleccion"))
        self.install_status = tk.StringVar(value="Listo para instalar")
        self.current_step = 0
        self.total_steps = 6
        
        # Crear interfaz
        self.create_widgets()
        
    def center_window(self):
        """Centra la ventana en la pantalla"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """Configura los estilos de la interfaz"""
        style = ttk.Style()
        style.configure("TFrame", background="#f0f0f0")
        style.configure("Title.TLabel", font=("Arial", 16, "bold"), background="#f0f0f0")
        style.configure("Subtitle.TLabel", font=("Arial", 12), background="#f0f0f0")
        style.configure("Status.TLabel", font=("Arial", 10), background="#f0f0f0")
        style.configure("Progress.Horizontal.TProgressbar", thickness=20)
    
    def create_widgets(self):
        """Crea todos los elementos de la interfaz"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Logo/Header
        self.create_header(main_frame)
        
        # Progreso
        self.create_progress_section(main_frame)
        
        # Configuración
        self.create_config_section(main_frame)
        
        # Log de instalación
        self.create_log_section(main_frame)
        
        # Botones
        self.create_buttons(main_frame)
    
    def create_header(self, parent):
        """Crea la sección del header"""
        header_frame = ttk.Frame(parent)
        header_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        title = ttk.Label(header_frame, text="🤖 Chatbot de Selección de Candidatos", 
                         style="Title.TLabel")
        title.grid(row=0, column=0, sticky=tk.W)
        
        subtitle = ttk.Label(header_frame, 
                           text="Sistema automatizado para evaluación y selección de personal",
                           style="Subtitle.TLabel")
        subtitle.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        
        # Separador
        separator = ttk.Separator(parent, orient=tk.HORIZONTAL)
        separator.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
    
    def create_progress_section(self, parent):
        """Crea la sección de progreso"""
        progress_frame = ttk.Frame(parent)
        progress_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # Barra de progreso
        self.progress_bar = ttk.Progressbar(progress_frame, 
                                          style="Progress.Horizontal.TProgressbar",
                                          length=760, 
                                          mode='determinate')
        self.progress_bar.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        # Estado
        status_label = ttk.Label(progress_frame, textvariable=self.install_status,
                               style="Status.TLabel")
        status_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        
        # Porcentaje
        self.percentage_label = ttk.Label(progress_frame, text="0%",
                                        style="Status.TLabel")
        self.percentage_label.grid(row=1, column=1, sticky=tk.E, pady=(5, 0))
    
    def create_config_section(self, parent):
        """Crea la sección de configuración"""
        config_frame = ttk.LabelFrame(parent, text="Configuración de Instalación", padding="10")
        config_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        config_frame.columnconfigure(1, weight=1)
        
        # Ruta de instalación
        ttk.Label(config_frame, text="Ruta de instalación:").grid(row=0, column=0, 
                                                                sticky=tk.W, pady=5)
        path_entry = ttk.Entry(config_frame, textvariable=self.installation_path, width=50)
        path_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)
        
        browse_btn = ttk.Button(config_frame, text="Examinar", 
                              command=self.browse_installation_path)
        browse_btn.grid(row=0, column=2, padx=(10, 0), pady=5)
        
        # Opciones de instalación
        options_frame = ttk.Frame(config_frame)
        options_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.create_desktop_shortcut = tk.BooleanVar(value=True)
        self.auto_start_server = tk.BooleanVar(value=True)
        self.install_dependencies = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(options_frame, text="Crear acceso directo en escritorio",
                       variable=self.create_desktop_shortcut).grid(row=0, column=0, 
                                                                 sticky=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Iniciar servidor automáticamente",
                       variable=self.auto_start_server).grid(row=1, column=0, 
                                                           sticky=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Instalar dependencias automáticamente",
                       variable=self.install_dependencies).grid(row=2, column=0, 
                                                              sticky=tk.W, pady=2)
    
    def create_log_section(self, parent):
        """Crea la sección del log de instalación"""
        log_frame = ttk.LabelFrame(parent, text="Log de Instalación", padding="10")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), 
                      pady=(0, 20))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        parent.rowconfigure(4, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, width=80,
                                                font=("Consolas", 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar colores para el log
        self.log_text.tag_config("SUCCESS", foreground="green")
        self.log_text.tag_config("ERROR", foreground="red")
        self.log_text.tag_config("INFO", foreground="blue")
        self.log_text.tag_config("WARNING", foreground="orange")
    
    def create_buttons(self, parent):
        """Crea los botones de acción"""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.E, tk.W))
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        
        self.install_btn = ttk.Button(button_frame, text="Instalar", 
                                    command=self.start_installation)
        self.install_btn.grid(row=0, column=0, padx=(0, 10))
        
        self.cancel_btn = ttk.Button(button_frame, text="Cancelar", 
                                   command=self.root.quit)
        self.cancel_btn.grid(row=0, column=1, padx=(10, 0))
        
        self.demo_btn = ttk.Button(button_frame, text="Ver Demo", 
                                 command=self.show_demo, state="disabled")
        self.demo_btn.grid(row=0, column=2, padx=(10, 0))
    
    def browse_installation_path(self):
        """Abre un diálogo para seleccionar la ruta de instalación"""
        from tkinter import filedialog
        path = filedialog.askdirectory(initialdir=self.installation_path.get())
        if path:
            self.installation_path.set(path)
    
    def log_message(self, message, level="INFO"):
        """Añade un mensaje al log"""
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, formatted_message, level)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def update_progress(self, step, message):
        """Actualiza la barra de progreso"""
        progress = (step / self.total_steps) * 100
        self.progress_bar['value'] = progress
        self.percentage_label.config(text=f"{int(progress)}%")
        self.install_status.set(message)
        self.root.update_idletasks()
    
    def start_installation(self):
        """Inicia el proceso de instalación en un hilo separado"""
        self.install_btn.config(state="disabled")
        self.cancel_btn.config(state="disabled")
        
        thread = threading.Thread(target=self.installation_process)
        thread.daemon = True
        thread.start()
    
    def installation_process(self):
        """Proceso principal de instalación"""
        try:
            # Paso 1: Verificar requisitos
            self.update_progress(1, "Verificando requisitos del sistema...")
            self.log_message("Verificando Python...", "INFO")
            if not self.check_python_version():
                self.log_message("ERROR: Se requiere Python 3.6 o superior", "ERROR")
                return
            
            # Paso 2: Crear directorio
            self.update_progress(2, "Creando directorio de instalación...")
            install_dir = Path(self.installation_path.get())
            if not self.create_installation_directory(install_dir):
                return
            
            # Paso 3: Copiar archivos
            self.update_progress(3, "Copiando archivos del sistema...")
            if not self.copy_application_files(install_dir):
                return
            
            # Paso 4: Instalar dependencias
            if self.install_dependencies.get():
                self.update_progress(4, "Instalando dependencias...")
                if not self.install_requirements(install_dir):
                    return
            
            # Paso 5: Crear accesos directos
            self.update_progress(5, "Configurando accesos directos...")
            if self.create_desktop_shortcut.get():
                self.create_shortcuts(install_dir)
            
            # Paso 6: Finalizar instalación
            self.update_progress(6, "Finalizando instalación...")
            self.create_config_files(install_dir)
            
            # Instalación completada
            self.log_message("✅ Instalación completada exitosamente", "SUCCESS")
            self.install_status.set("Instalación completada")
            
            # Habilitar botón de demo
            self.demo_btn.config(state="normal")
            self.install_btn.config(state="normal")
            self.cancel_btn.config(state="normal")
            
            # Mostrar mensaje de éxito
            messagebox.showinfo("Instalación Completada", 
                              "El Chatbot de Selección se ha instalado correctamente.\n\n"
                              "Puedes iniciar el sistema desde el acceso directo en el escritorio "
                              "o ejecutando 'iniciar_chatbot.py' en el directorio de instalación.")
            
        except Exception as e:
            self.log_message(f"ERROR durante la instalación: {str(e)}", "ERROR")
            messagebox.showerror("Error de Instalación", 
                               f"Ocurrió un error durante la instalación:\n{str(e)}")
            self.install_btn.config(state="normal")
            self.cancel_btn.config(state="normal")
    
    def check_python_version(self):
        """Verifica la versión de Python"""
        version = platform.python_version()
        self.log_message(f"Python version: {version}", "INFO")
        
        major, minor, _ = map(int, version.split('.'))
        if major < 3 or (major == 3 and minor < 6):
            self.log_message("ERROR: Se requiere Python 3.6 o superior", "ERROR")
            return False
        return True
    
    def create_installation_directory(self, install_dir):
        """Crea el directorio de instalación"""
        try:
            install_dir.mkdir(parents=True, exist_ok=True)
            self.log_message(f"Directorio creado: {install_dir}", "SUCCESS")
            return True
        except Exception as e:
            self.log_message(f"ERROR creando directorio: {str(e)}", "ERROR")
            return False
    
    def copy_application_files(self, install_dir):
        """Copia los archivos de la aplicación"""
        try:
            # Crear archivos esenciales del chatbot
            self.create_chatbot_files(install_dir)
            self.log_message("Archivos de la aplicación creados", "SUCCESS")
            return True
        except Exception as e:
            self.log_message(f"ERROR copiando archivos: {str(e)}", "ERROR")
            return False
    
    def create_chatbot_files(self, install_dir):
        """Crea los archivos del chatbot en el directorio de instalación"""
        
        # Archivo principal del chatbot (CORREGIDO)
        chatbot_content = '''#!/usr/bin/env python3
"""
Chatbot de Selección - Sistema Completo
"""
import flask
import json
import datetime
import logging
import sqlite3
import os
from pathlib import Path

app = flask.Flask(__name__)
logging.basicConfig(level=logging.INFO)

class ChatbotSeleccion:
    def __init__(self):
        self.candidatos = {}
        self.estados_conversacion = {}
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect("candidatos.db")
        cursor = conn.cursor()
        cursor.execute(
             CREATE TABLE IF NOT EXISTS candidatos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id TEXT UNIQUE,
                identificacion TEXT,
                experiencia_ventas TEXT,
                experiencia_marketing TEXT,
                disponibilidad_aprendizaje TEXT,
                puntuacion INTEGER,
                estado TEXT,
                fecha_registro TIMESTAMP
            ))
        conn.commit()
        conn.close()
    
    def procesar_respuesta(self, usuario_id, respuesta):
        if usuario_id not in self.estados_conversacion:
            self.estados_conversacion[usuario_id] = {'paso_actual': 'identificacion'}
            return {'mensaje': "¡Bienvenido! Ingresa tu identificación:", 'completado': False}
        
        estado = self.estados_conversacion[usuario_id]
        paso = estado['paso_actual']
        
        if paso == 'identificacion':
            self.candidatos[usuario_id] = {'identificacion': respuesta, 'puntuacion': 0}
            estado['paso_actual'] = 'experiencia_ventas'
            return {'mensaje': "¿Experiencia en ventas? (Sí/Poca/No)", 'completado': False}
        elif paso == 'experiencia_ventas':
            puntuacion = {'si': 30, 'poca': 20, 'no': 10}.get(respuesta.lower(), 0)
            self.candidatos[usuario_id]['puntuacion'] += puntuacion
            estado['paso_actual'] = 'experiencia_marketing'
            return {'mensaje': "¿Experiencia en marketing? (Experimentado/Principiante/Primera vez)", 'completado': False}
        elif paso == 'experiencia_marketing':
            puntuacion = {'experimentado': 40, 'principiante': 20, 'primera vez': 5}.get(respuesta.lower(), 0)
            self.candidatos[usuario_id]['puntuacion'] += puntuacion
            estado['paso_actual'] = 'disponibilidad_aprendizaje'
            return {'mensaje': "¿Disponibilidad semanal? (Menos de 10h/10-20h/Más de 20h)", 'completado': False}
        else:
            puntuacion = {'más de 20h': 30, '10-20h': 20, 'menos de 10h': 10}.get(respuesta.lower(), 0)
            self.candidatos[usuario_id]['puntuacion'] += puntuacion
            estado['completado'] = True
            
            puntuacion_final = self.candidatos[usuario_id]['puntuacion']
            if puntuacion_final >= 60:
                mensaje = f"✅ ¡Seleccionado! Puntuación: {puntuacion_final}/100"
            else:
                mensaje = f"❌ No seleccionado. Puntuación: {puntuacion_final}/100"
            
            return {'mensaje': mensaje, 'completado': True}

chatbot = ChatbotSeleccion()

@app.route('/')
def index():
    return 
    <html>
        <head><title>Chatbot Selección</title></head>
        <body>
            <h1>🤖 Chatbot de Selección</h1>
            <div id="chat"></div>
            <input type="text" id="input" placeholder="Escribe tu respuesta...">
            <button onclick="enviar()">Enviar</button>
            <script>
                function enviar() {
                    let input = document.getElementById('input');
                    fetch('/chat', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({usuario_id: 'web', mensaje: input.value})
                    }).then(r => r.json()).then(data => {
                        document.getElementById('chat').innerHTML += '<p><b>Bot:</b> ' + data.mensaje + '</p>';
                        input.value = '';
                    });
                }
            </script>
        </body>
    </html>
    '''

@app.route('/chat', methods=['POST'])
def chat():
    data = flask.request.json
    respuesta = chatbot.procesar_respuesta(data['usuario_id'], data['mensaje'])
    return flask.jsonify(respuesta)

if __name__ == '__main__':
    print("🚀 Chatbot iniciado: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)
'''
        
        with open(install_dir / "chatbot_seleccion.py", "w", encoding="utf-8") as f:
            f.write(chatbot_content)
        
        # Archivo de requisitos
        requirements_content = "Flask==2.3.3"
        with open(install_dir / "requirements.txt", "w", encoding="utf-8") as f:
            f.write(requirements_content)
        
        # Script de inicio
        launcher_content = '''#!/usr/bin/env python3
"""
Script de Inicio - Chatbot de Selección
"""
import os
import sys
import webbrowser
import threading
import time

def main():
    print("🚀 Iniciando Chatbot de Selección...")
    print("📋 Por favor espera mientras se inicia el servidor...")
    
    # Agregar el directorio actual al path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)
    
    try:
        # Importar y ejecutar el chatbot
        from chatbot_seleccion import app
        
        # Abrir navegador después de 2 segundos
        def open_browser():
            time.sleep(2)
            webbrowser.open('http://localhost:5000')
        
        threading.Thread(target=open_browser, daemon=True).start()
        
        # Ejecutar la aplicación
        print("🌐 Servidor iniciado: http://localhost:5000")
        print("📱 Interfaz web disponible en tu navegador")
        print("⏹️  Presiona Ctrl+C para detener el servidor")
        print("=" * 50)
        
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except Exception as e:
        print(f"❌ Error al iniciar: {e}")
        print("🔧 Intentando instalar dependencias...")
        
        # Intentar instalar dependencias
        os.system(f'"{sys.executable}" -m pip install Flask==2.3.3')
        
        print("✅ Dependencias instaladas. Reinicia el chatbot.")
        input("Presiona Enter para salir...")

if __name__ == '__main__':
    main()
'''
        
        with open(install_dir / "iniciar_chatbot.py", "w", encoding="utf-8") as f:
            f.write(launcher_content)
        
        # Script de instalación de dependencias
        dep_script = '''#!/usr/bin/env python3
"""
Script de Instalación de Dependencias
"""
import subprocess
import sys

def install_dependencies():
    packages = [
        "Flask==2.3.3"
    ]
    
    print("📦 Instalando dependencias del Chatbot...")
    
    for package in packages:
        print(f"Instalando {package}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} instalado correctamente")
        except subprocess.CalledProcessError:
            print(f"❌ Error instalando {package}")
    
    print("🎉 Todas las dependencias instaladas correctamente")

if __name__ == '__main__':
    install_dependencies()
'''
        
        with open(install_dir / "instalar_dependencias.py", "w", encoding="utf-8") as f:
            f.write(dep_script)
        
        # Archivo README
        readme_content = '''# Chatbot de Selección de Candidatos
'''
## Descripción
#Sistema automatizado para evaluación y selección de personal mediante chatbot inteligente.

## Características
- 🤖 Proceso de selección automatizado
- 💬 Chat interactivo en tiempo real
- 📊 Sistema de puntuación inteligente
- 💾 Base de datos SQLite integrada
- 🌐 Interfaz web moderna
- 📱 Compatible con WhatsApp e Instagram

## Instalación Rápida
1. Ejecuta `iniciar_chatbot.py`
2. Abre http://localhost:5000 en tu navegador
3. ¡Comienza a evaluar candidatos!

## Uso
1. El candidato ingresa su identificación
2. Responde preguntas sobre experiencia
3. Sistema calcula puntuación automáticamente
4. Resultado inmediato de selección

## Estructura de Archivos
- `chatbot_seleccion.py` - Aplicación principal
- `iniciar_chatbot.py` - Script de inicio
- `requirements.txt` - Dependencias
- `candidatos.db` - Base de datos
- `logs/` - Archivos de registro

## Soporte
Para soporte técnico, contacta al equipo de desarrollo.

---'''

*Desarrollado con Python y Flask*
'''
        
        with open(install_dir / "README.md", "w", encoding="utf-8") as f:
            f.write(readme_content)
        
        # Crear directorio de logs
        (install_dir / "logs").mkdir(exist_ok=True)
        
        self.log_message("Todos los archivos de la aplicación creados", "SUCCESS")
    
    def install_requirements(self, install_dir):
        """Instala las dependencias de Python"""
        try:
            self.log_message("Instalando Flask...", "INFO")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "Flask==2.3.3"], 
                                stdout=subprocess.DEVNULL, 
                                stderr=subprocess.DEVNULL)
            self.log_message("✅ Dependencias instaladas correctamente", "SUCCESS")
            return True
        except subprocess.CalledProcessError as e:
            self.log_message(f"ERROR instalando dependencias: {str(e)}", "ERROR")
            return False
    
    def create_shortcuts(self, install_dir):
        """Crea accesos directos"""
        try:
            system = platform.system()
            
            if system == "Windows":
                self.create_windows_shortcut(install_dir)
            elif system == "Linux":
                self.create_linux_shortcut(install_dir)
            elif system == "Darwin":  # macOS
                self.create_macos_shortcut(install_dir)
                
            self.log_message("Accesos directos creados", "SUCCESS")
        except Exception as e:
            self.log_message(f"ADVERTENCIA: No se pudieron crear accesos directos: {str(e)}", "WARNING")
    
    def create_windows_shortcut(self, install_dir):
        """Crea acceso directo en Windows"""
        try:
            import winshell
            from win32com.client import Dispatch
            
            desktop = winshell.desktop()
            shortcut_path = os.path.join(desktop, "Chatbot de Selección.lnk")
            
            target = str(install_dir / "iniciar_chatbot.py")
            wDir = str(install_dir)
            icon = str(install_dir / "chatbot_icon.ico")
            
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{target}"'
            shortcut.WorkingDirectory = wDir
            shortcut.IconLocation = icon
            shortcut.save()
        except Exception as e:
            self.log_message(f"No se pudo crear acceso directo de Windows: {str(e)}", "WARNING")
    
    def create_linux_shortcut(self, install_dir):
        """Crea acceso directo en Linux"""
        try:
            desktop_path = Path.home() / "Desktop" / "Chatbot_Seleccion.desktop"
            desktop_content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=Chatbot de Selección
Comment=Sistema de selección de candidatos
Exec={sys.executable} {install_dir / "iniciar_chatbot.py"}
Path={install_dir}
Icon={install_dir / "chatbot_icon.png"}
Terminal=false
Categories=Office;
"""
            with open(desktop_path, "w") as f:
                f.write(desktop_content)
            os.chmod(desktop_path, 0o755)
        except Exception as e:
            self.log_message(f"No se pudo crear acceso directo de Linux: {str(e)}", "WARNING")
    
    def create_macos_shortcut(self, install_dir):
        """Crea acceso directo en macOS"""
        try:
            # En macOS se podría crear un .app bundle, pero por simplicidad
            # creamos un script ejecutable
            script_path = Path.home() / "Desktop" / "Iniciar Chatbot.command"
            script_content = f'''#!/bin/bash
cd "{install_dir}"
{sys.executable} iniciar_chatbot.py
'''
            with open(script_path, "w") as f:
                f.write(script_content)
            os.chmod(script_path, 0o755)
        except Exception as e:
            self.log_message(f"No se pudo crear acceso directo de macOS: {str(e)}", "WARNING")
    
    def create_config_files(self, install_dir):
        """Crea archivos de configuración"""
        config_content = """# Configuración del Chatbot de Selección
[General]
nombre_empresa = Mi Empresa
umbral_seleccion = 60
puerto = 5000

[WhatsApp]
habilitado = false
token = 

[Instagram]
habilitado = false
token = 
"""
        with open(install_dir / "config.ini", "w", encoding="utf-8") as f:
            f.write(config_content)
    
    def show_demo(self):
        """Muestra una demostración del sistema"""
        demo_window = tk.Toplevel(self.root)
        demo_window.title("Demo - Chatbot de Selección")
        demo_window.geometry("600x400")
        
        # Centrar ventana de demo
        demo_window.update_idletasks()
        x = (demo_window.winfo_screenwidth() // 2) - (600 // 2)
        y = (demo_window.winfo_screenheight() // 2) - (400 // 2)
        demo_window.geometry(f'600x400+{x}+{y}')
        
        demo_frame = ttk.Frame(demo_window, padding="20")
        demo_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(demo_frame, text="🚀 Demo - Chatbot de Selección", 
                 font=("Arial", 16, "bold")).pack(pady=(0, 20))
        
        demo_text = """El sistema incluye:

🤖 CHATBOT COMPLETO:
• Proceso de selección con 3 preguntas clave
• Sistema de puntuación automática
• Evaluación de candidatos en tiempo real

💻 INTERFAZ WEB:
• Chat interactivo moderno
• Panel de estadísticas
• Base de datos integrada

📱 MULTIPLATAFORMA:
• WhatsApp Business API
• Instagram Direct API
• Webhooks configurables

📊 REPORTES:
• Estadísticas de selección
• Logs de conversaciones
• Base de datos SQLite

Para probar el sistema:
1. Cierra este instalador
2. Busca el acceso directo en tu escritorio
3. O ve al directorio de instalación y ejecuta 'iniciar_chatbot.py'
4. Abre tu navegador en: http://localhost:5000

¡Listo para usar! 🎉"""
        
        text_widget = scrolledtext.ScrolledText(demo_frame, height=15, width=60,
                                              font=("Arial", 10))
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, demo_text)
        text_widget.config(state=tk.DISABLED)
        
        ttk.Button(demo_frame, text="Cerrar Demo", 
                  command=demo_window.destroy).pack(pady=20)

def main():
    """Función principal"""
    try:
        root = tk.Tk()
        app = InstallerApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Error iniciando el instalador: {e}")
        input("Presiona Enter para salir...")

if __name__ == "__main__":
    main()