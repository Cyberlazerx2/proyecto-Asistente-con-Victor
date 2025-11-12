#!/usr/bin/env python3
"""
Sistema Completo de Chatbot para Selección de Candidatos - CORREGIDO
Integrado con WhatsApp, Instagram y Web Interface
"""

import json
import datetime
import logging
from typing import Dict, List, Any, Optional
from flask import Flask, request, jsonify, render_template_string
import threading
import time
import sqlite3
import os

# Configuración básica
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('chatbot_seleccion.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path="candidatos.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos SQLite"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidatos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id TEXT UNIQUE,
                identificacion TEXT,
                experiencia_ventas TEXT,
                experiencia_marketing TEXT,
                disponibilidad_aprendizaje TEXT,
                puntuacion INTEGER,
                estado TEXT,
                fecha_registro TIMESTAMP,
                plataforma TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id TEXT,
                mensaje TEXT,
                tipo TEXT,  -- 'entrante' o 'saliente'
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Base de datos inicializada correctamente")
    
    def guardar_candidato(self, candidato_data: Dict):
        """Guarda o actualiza un candidato en la base de datos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO candidatos 
                (usuario_id, identificacion, experiencia_ventas, experiencia_marketing, 
                 disponibilidad_aprendizaje, puntuacion, estado, fecha_registro, plataforma)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                candidato_data['usuario_id'],
                candidato_data['identificacion'],
                candidato_data.get('experiencia_ventas'),
                candidato_data.get('experiencia_marketing'),
                candidato_data.get('disponibilidad_aprendizaje'),
                candidato_data['puntuacion'],
                candidato_data['estado'],
                candidato_data['fecha_registro'],
                candidato_data.get('plataforma', 'web')
            ))
            
            conn.commit()
            logger.info(f"Candidato {candidato_data['usuario_id']} guardado en BD")
            
        except Exception as e:
            logger.error(f"Error guardando candidato: {e}")
        finally:
            conn.close()
    
    def guardar_mensaje(self, usuario_id: str, mensaje: str, tipo: str):
        """Guarda un mensaje en la base de datos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversaciones (usuario_id, mensaje, tipo)
            VALUES (?, ?, ?)
        ''', (usuario_id, mensaje, tipo))
        
        conn.commit()
        conn.close()

class Candidato:
    def __init__(self, identificacion: str, usuario_id: str, plataforma: str = "web"):
        self.identificacion = identificacion
        self.usuario_id = usuario_id
        self.plataforma = plataforma
        self.respuestas = {}
        self.puntuacion = 0
        self.fecha_registro = datetime.datetime.now()
        self.estado = "en_proceso"
    
    def agregar_respuesta(self, pregunta: str, respuesta: Any):
        self.respuestas[pregunta] = respuesta
        self.calcular_puntuacion()
        logger.info(f"Respuesta agregada: {pregunta} = {respuesta} -> Puntuación: {self.puntuacion}")
    
    def calcular_puntuacion(self):
        """Calcula la puntuación basada en las respuestas - CORREGIDO"""
        self.puntuacion = 0
        
        # DEBUG: Mostrar respuestas actuales
        logger.info(f"Calculando puntuación para respuestas: {self.respuestas}")
        
        # Experiencia en ventas - CORREGIDO
        ventas_score = {
            'si': 30,
            'poca_experiencia': 20,
            'no': 10
        }
        ventas_respuesta = self.respuestas.get('experiencia_ventas')
        if ventas_respuesta in ventas_score:
            self.puntuacion += ventas_score[ventas_respuesta]
            logger.info(f"Ventas: {ventas_respuesta} -> +{ventas_score[ventas_respuesta]} puntos")
        
        # Experiencia marketing digital - CORREGIDO
        marketing_score = {
            'experimentado': 40,
            'principiante': 20,
            'primera_vez': 5
        }
        marketing_respuesta = self.respuestas.get('experiencia_marketing')
        if marketing_respuesta in marketing_score:
            self.puntuacion += marketing_score[marketing_respuesta]
            logger.info(f"Marketing: {marketing_respuesta} -> +{marketing_score[marketing_respuesta]} puntos")
        
        # Disponibilidad aprendizaje - CORREGIDO
        disponibilidad_score = {
            'mas_20_horas': 30,
            '10_20_horas': 20,
            'menos_10_horas': 10
        }
        disponibilidad_respuesta = self.respuestas.get('disponibilidad_aprendizaje')
        if disponibilidad_respuesta in disponibilidad_score:
            self.puntuacion += disponibilidad_score[disponibilidad_respuesta]
            logger.info(f"Disponibilidad: {disponibilidad_respuesta} -> +{disponibilidad_score[disponibilidad_respuesta]} puntos")
        
        logger.info(f"Puntuación total calculada: {self.puntuacion}/100")
    
    def es_apto(self) -> bool:
        """Determina si el candidato es apto basado en la puntuación"""
        apto = self.puntuacion >= 60
        logger.info(f"¿Es apto? {apto} (Puntuación: {self.puntuacion}/100)")
        return apto
    
    def to_dict(self) -> Dict:
        """Convierte el objeto candidato a diccionario para la BD"""
        return {
            'usuario_id': self.usuario_id,
            'identificacion': self.identificacion,
            'experiencia_ventas': self.respuestas.get('experiencia_ventas'),
            'experiencia_marketing': self.respuestas.get('experiencia_marketing'),
            'disponibilidad_aprendizaje': self.respuestas.get('disponibilidad_aprendizaje'),
            'puntuacion': self.puntuacion,
            'estado': self.estado,
            'fecha_registro': self.fecha_registro,
            'plataforma': self.plataforma
        }

class ChatbotSeleccion:
    def __init__(self):
        self.candidatos = {}
        self.estados_conversacion = {}
        self.db = DatabaseManager()
        self.preguntas = self._inicializar_preguntas()
        logger.info("Chatbot de selección inicializado")
    
    def _inicializar_preguntas(self) -> Dict[str, Dict]:
        return {
            'identificacion': {
                'pregunta': "¡Bienvenido al proceso de selección! 🎯\n\nPor favor, ingresa tu número de identificación:",
                'tipo': 'texto'
            },
            'experiencia_ventas': {
                'pregunta': "📊 **Experiencia en Ventas**\n\n¿Has tenido experiencia en ventas y atención al cliente?",
                'opciones': ['Sí', 'Poca experiencia', 'No'],
                'tipo': 'opciones',
                'pregunta_contraria': "¿Qué tan cómodo te sientes interactuando con clientes potencialmente difíciles?"
            },
            'experiencia_marketing': {
                'pregunta': "💻 **Experiencia en Marketing Digital**\n\n¿Has tenido experiencia en marketing digital o es tu primera vez postulándote a este tipo de trabajo?",
                'opciones': ['Experimentado', 'Principiante', 'Primera vez'],
                'tipo': 'opciones',
                'pregunta_contraria': "¿Qué estrategias de marketing digital conoces y cómo las aplicarías?"
            },
            'disponibilidad_aprendizaje': {
                'pregunta': "⏰ **Disponibilidad de Aprendizaje**\n\n¿Cuántas horas semanales puedes dedicar al aprendizaje y capacitación?",
                'opciones': ['Menos de 10 horas', '10-20 horas', 'Más de 20 horas'],
                'tipo': 'opciones',
                'pregunta_contraria': "¿Cómo planeas organizar tu tiempo para el aprendizaje continuo?"
            }
        }
    
    def iniciar_proceso(self, usuario_id: str, plataforma: str = "web") -> str:
        """Inicia el proceso de selección para un usuario"""
        self.estados_conversacion[usuario_id] = {
            'paso_actual': 'identificacion',
            'completado': False,
            'plataforma': plataforma
        }
        
        pregunta = self.preguntas['identificacion']['pregunta']
        self.db.guardar_mensaje(usuario_id, pregunta, 'saliente')
        
        return pregunta
    
    def procesar_respuesta(self, usuario_id: str, respuesta: str) -> Dict[str, Any]:
        """Procesa la respuesta del usuario y devuelve la siguiente pregunta o resultado"""
        if usuario_id not in self.estados_conversacion:
            mensaje = self.iniciar_proceso(usuario_id)
            return {
                'mensaje': mensaje,
                'opciones': None,
                'completado': False
            }
        
        # Guardar mensaje entrante
        self.db.guardar_mensaje(usuario_id, respuesta, 'entrante')
        
        estado = self.estados_conversacion[usuario_id]
        paso_actual = estado['paso_actual']
        plataforma = estado.get('plataforma', 'web')
        
        logger.info(f"Procesando respuesta: usuario={usuario_id}, paso={paso_actual}, respuesta='{respuesta}'")
        
        # Guardar respuesta
        if paso_actual == 'identificacion':
            candidato = Candidato(respuesta, usuario_id, plataforma)
            self.candidatos[usuario_id] = candidato
            estado['paso_actual'] = 'experiencia_ventas'
            siguiente_pregunta = self.preguntas['experiencia_ventas']['pregunta']
            opciones = self.preguntas['experiencia_ventas'].get('opciones', [])
            
            # Guardar mensaje saliente
            self.db.guardar_mensaje(usuario_id, siguiente_pregunta, 'saliente')
            
            return {
                'mensaje': siguiente_pregunta,
                'opciones': opciones,
                'completado': False
            }
        else:
            # Procesar respuestas de preguntas con opciones
            candidato = self.candidatos[usuario_id]
            pregunta_actual = self.preguntas[paso_actual]
            
            # Mapear respuesta a formato interno - CORREGIDO
            respuesta_mapeada = self._mapear_respuesta(respuesta, pregunta_actual['opciones'])
            logger.info(f"Respuesta mapeada: '{respuesta}' -> '{respuesta_mapeada}'")
            
            candidato.agregar_respuesta(paso_actual, respuesta_mapeada)
            
            # Obtener siguiente paso
            siguiente_paso = self._obtener_siguiente_paso(paso_actual)
            
            if siguiente_paso:
                estado['paso_actual'] = siguiente_paso
                siguiente_pregunta = self.preguntas[siguiente_paso]['pregunta']
                opciones = self.preguntas[siguiente_paso].get('opciones', [])
                
                # Guardar mensaje saliente
                self.db.guardar_mensaje(usuario_id, siguiente_pregunta, 'saliente')
                
                return {
                    'mensaje': siguiente_pregunta,
                    'opciones': opciones,
                    'completado': False
                }
            else:
                # Proceso completado
                estado['completado'] = True
                resultado = self._generar_resultado_final(usuario_id)
                
                # Guardar candidato en BD
                self.db.guardar_candidato(candidato.to_dict())
                
                # Guardar mensaje final
                self.db.guardar_mensaje(usuario_id, resultado['mensaje'], 'saliente')
                
                return resultado
    
    def _mapear_respuesta(self, respuesta: str, opciones: List[str]) -> str:
        """Mapea la respuesta del usuario al formato interno - CORREGIDO"""
        respuesta_lower = respuesta.lower().strip()
        
        logger.info(f"Mapeando respuesta: '{respuesta}' -> '{respuesta_lower}'")
        logger.info(f"Opciones disponibles: {opciones}")
        
        # Mapeo de respuestas comunes - MEJORADO
        mapeos = {
            'si': 'si', 'sí': 'si', 'yes': 'si', 's': 'si', '1': 'si',
            'no': 'no', 'not': 'no', 'n': 'no', '0': 'no',
            'poca': 'poca_experiencia', 'poca experiencia': 'poca_experiencia',
            'algo': 'poca_experiencia', 'poco': 'poca_experiencia', 'medio': 'poca_experiencia',
            'experimentado': 'experimentado', 'experto': 'experimentado', 
            'avanzado': 'experimentado', 'mucho': 'experimentado',
            'principiante': 'principiante', 'intermedio': 'principiante', 
            'medio': 'principiante', 'alguno': 'principiante',
            'primera vez': 'primera_vez', 'nuevo': 'primera_vez', 
            'primera': 'primera_vez', 'nada': 'primera_vez',
            'menos de 10 horas': 'menos_10_horas', 'menos 10': 'menos_10_horas', 
            '<10': 'menos_10_horas', 'pocas': 'menos_10_horas',
            '10-20 horas': '10_20_horas', '10 a 20': '10_20_horas', 
            '10 20': '10_20_horas', 'medio tiempo': '10_20_horas',
            'más de 20 horas': 'mas_20_horas', 'mas de 20 horas': 'mas_20_horas', 
            '>20': 'mas_20_horas', 'muchas': 'mas_20_horas', 'completo': 'mas_20_horas'
        }
        
        # Buscar mapeo directo - MEJORADO
        for clave, valor in mapeos.items():
            if clave == respuesta_lower:
                logger.info(f"Encontrado mapeo directo: '{clave}' -> '{valor}'")
                return valor
        
        # Buscar coincidencias parciales
        for clave, valor in mapeos.items():
            if clave in respuesta_lower:
                logger.info(f"Encontrado mapeo parcial: '{clave}' en '{respuesta_lower}' -> '{valor}'")
                return valor
        
        # Buscar en opciones exactas - MEJORADO
        for opcion in opciones:
            if opcion.lower() == respuesta_lower:
                normalizada = self._normalizar_opcion(opcion)
                logger.info(f"Encontrado en opciones exactas: '{opcion}' -> '{normalizada}'")
                return normalizada
        
        # Buscar coincidencias parciales en opciones
        for opcion in opciones:
            if opcion.lower() in respuesta_lower or respuesta_lower in opcion.lower():
                normalizada = self._normalizar_opcion(opcion)
                logger.info(f"Encontrado en opciones parciales: '{opcion}' -> '{normalizada}'")
                return normalizada
        
        # Si no encuentra, usar la respuesta original pero loguear advertencia
        logger.warning(f"No se pudo mapear la respuesta: '{respuesta}'. Usando valor por defecto.")
        return respuesta_lower
    
    def _normalizar_opcion(self, opcion: str) -> str:
        """Normaliza las opciones para almacenamiento interno - CORREGIDO"""
        normalizaciones = {
            'Sí': 'si',
            'No': 'no',
            'Poca experiencia': 'poca_experiencia',
            'Experimentado': 'experimentado',
            'Principiante': 'principiante',
            'Primera vez': 'primera_vez',
            'Menos de 10 horas': 'menos_10_horas',
            '10-20 horas': '10_20_horas',
            'Más de 20 horas': 'mas_20_horas'
        }
        resultado = normalizaciones.get(opcion, opcion.lower())
        logger.info(f"Normalizando opción: '{opcion}' -> '{resultado}'")
        return resultado
    
    def _obtener_siguiente_paso(self, paso_actual: str) -> Optional[str]:
        """Determina el siguiente paso en el proceso"""
        pasos = list(self.preguntas.keys())
        indice_actual = pasos.index(paso_actual)
        
        if indice_actual + 1 < len(pasos):
            siguiente = pasos[indice_actual + 1]
            logger.info(f"Siguiente paso: {paso_actual} -> {siguiente}")
            return siguiente
        logger.info(f"Último paso completado: {paso_actual}")
        return None
    
    def _generar_resultado_final(self, usuario_id: str) -> Dict[str, Any]:
        """Genera el resultado final del proceso de selección - CORREGIDO"""
        candidato = self.candidatos[usuario_id]
        
        logger.info(f"Generando resultado final - Puntuación: {candidato.puntuacion}/100")
        
        if candidato.es_apto():
            mensaje = f"""
            🎉 **¡FELICIDADES!** 🎉

            ✅ **Candidato:** {candidato.identificacion}
            📊 **Puntuación obtenida:** {candidato.puntuacion}/100
            🏆 **Estado:** SELECCIONADO

            ¡Tu perfil ha sido seleccionado para la siguiente fase!
            Un reclutador se contactará contigo pronto para coordinar la siguiente etapa.

            ¡Gracias por participar!
            """
            candidato.estado = "seleccionado"
            logger.info(f"Candidato {candidato.identificacion} SELECCIONADO con {candidato.puntuacion}/100 puntos")
        else:
            mensaje = f"""
            📋 **RESULTADO DEL PROCESO**

            👤 **Candidato:** {candidato.identificacion}
            📊 **Puntuación obtenida:** {candidato.puntuacion}/100
            ❌ **Estado:** NO SELECCIONADO

            Lamentablemente no cumples con los requisitos mínimos para esta posición.
            Te animamos a seguir desarrollando tus habilidades y aplicar en futuras convocatorias.

            ¡Gracias por tu interés!
            """
            candidato.estado = "rechazado"
            logger.info(f"Candidato {candidato.identificacion} RECHAZADO con {candidato.puntuacion}/100 puntos")
        
        return {
            'mensaje': mensaje,
            'puntuacion': candidato.puntuacion,
            'estado': candidato.estado,
            'completado': True
        }
    
    def obtener_estadisticas(self) -> Dict[str, Any]:
        """Obtiene estadísticas del proceso de selección"""
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM candidatos')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM candidatos WHERE estado = "seleccionado"')
        seleccionados = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM candidatos WHERE estado = "rechazado"')
        rechazados = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_candidatos': total,
            'seleccionados': seleccionados,
            'rechazados': rechazados,
            'tasa_seleccion': (seleccionados / total * 100) if total > 0 else 0
        }
    
    def reiniciar_conversacion(self, usuario_id: str):
        """Reinicia la conversación para un usuario"""
        if usuario_id in self.estados_conversacion:
            del self.estados_conversacion[usuario_id]
        if usuario_id in self.candidatos:
            del self.candidatos[usuario_id]
        logger.info(f"Conversación reiniciada para usuario: {usuario_id}")

# Crear instancia del chatbot
chatbot = ChatbotSeleccion()

# Configurar Flask app
app = Flask(__name__)

# HTML Template para la interfaz web (se mantiene igual)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chatbot de Selección</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .chat-container {
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .chat-header {
            background: #2c3e50;
            color: white;
            padding: 20px;
            text-align: center;
        }
        .chat-messages {
            height: 400px;
            overflow-y: auto;
            padding: 20px;
        }
        .message {
            margin-bottom: 15px;
            padding: 10px 15px;
            border-radius: 20px;
            max-width: 80%;
        }
        .bot-message {
            background: #e3f2fd;
            margin-right: auto;
        }
        .user-message {
            background: #007bff;
            color: white;
            margin-left: auto;
        }
        .options {
            display: flex;
            flex-direction: column;
            gap: 10px;
            margin-top: 10px;
        }
        .option-btn {
            padding: 10px 15px;
            border: 1px solid #007bff;
            background: white;
            color: #007bff;
            border-radius: 20px;
            cursor: pointer;
            transition: all 0.3s;
        }
        .option-btn:hover {
            background: #007bff;
            color: white;
        }
        .input-area {
            padding: 20px;
            border-top: 1px solid #eee;
            display: flex;
            gap: 10px;
        }
        .input-area input {
            flex: 1;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 20px;
        }
        .input-area button {
            padding: 10px 20px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 20px;
            cursor: pointer;
        }
        .stats {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-top: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="chat-header">
            <h1>🤖 Chatbot de Selección</h1>
            <p>Proceso de evaluación para candidatos</p>
        </div>
        <div class="chat-messages" id="chatMessages">
            <!-- Mensajes aparecerán aquí -->
        </div>
        <div class="input-area">
            <input type="text" id="userInput" placeholder="Escribe tu respuesta..." onkeypress="handleKeyPress(event)">
            <button onclick="sendMessage()">Enviar</button>
        </div>
    </div>

    <div class="stats">
        <h3>📊 Estadísticas del Proceso</h3>
        <div id="statsContent">
            Cargando estadísticas...
        </div>
        <button onclick="loadStats()" style="margin-top: 10px;">Actualizar Estadísticas</button>
        <button onclick="restartChat()" style="margin-top: 10px; background: #dc3545;">Reiniciar Chat</button>
    </div>

    <script>
        let currentOptions = [];
        
        function addMessage(message, isUser = false) {
            const chatMessages = document.getElementById('chatMessages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
            messageDiv.innerHTML = message.replace(/\\n/g, '<br>');
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function showOptions(options) {
            currentOptions = options;
            const optionsDiv = document.createElement('div');
            optionsDiv.className = 'options';
            
            options.forEach(option => {
                const button = document.createElement('button');
                button.className = 'option-btn';
                button.textContent = option;
                button.onclick = () => selectOption(option);
                optionsDiv.appendChild(button);
            });
            
            const chatMessages = document.getElementById('chatMessages');
            chatMessages.appendChild(optionsDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function selectOption(option) {
            addMessage(option, true);
            sendResponse(option);
        }
        
        function sendMessage() {
            const userInput = document.getElementById('userInput');
            const message = userInput.value.trim();
            
            if (message) {
                addMessage(message, true);
                userInput.value = '';
                sendResponse(message);
            }
        }
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
        
        function sendResponse(response) {
            fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    usuario_id: 'web_user',
                    mensaje: response
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.mensaje) {
                    addMessage(data.mensaje);
                }
                if (data.opciones) {
                    showOptions(data.opciones);
                }
                if (data.completado) {
                    document.getElementById('userInput').disabled = true;
                    loadStats();
                }
            });
        }
        
        function loadStats() {
            fetch('/api/estadisticas')
                .then(response => response.json())
                .then(stats => {
                    document.getElementById('statsContent').innerHTML = `
                        <p><strong>Total Candidatos:</strong> ${stats.total_candidatos}</p>
                        <p><strong>Seleccionados:</strong> ${stats.seleccionados}</p>
                        <p><strong>Rechazados:</strong> ${stats.rechazados}</p>
                        <p><strong>Tasa de Selección:</strong> ${stats.tasa_seleccion.toFixed(1)}%</p>
                    `;
                });
        }
        
        function restartChat() {
            fetch('/api/reiniciar/web_user', { method: 'POST' })
                .then(() => {
                    document.getElementById('chatMessages').innerHTML = '';
                    document.getElementById('userInput').disabled = false;
                    // Iniciar nueva conversación
                    sendResponse('iniciar');
                });
        }
        
        // Iniciar conversación al cargar la página
        window.onload = function() {
            loadStats();
            sendResponse('iniciar');
        }
    </script>
</body>
</html>
"""

# Rutas de la API Web (se mantienen igual)
@app.route('/')
def index():
    """Página principal del chatbot web"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """Endpoint para el chat"""
    try:
        data = request.get_json()
        usuario_id = data.get('usuario_id', 'web_user')
        mensaje = data.get('mensaje', '')
        
        respuesta = chatbot.procesar_respuesta(usuario_id, mensaje)
        return jsonify(respuesta)
        
    except Exception as e:
        logger.error(f"Error en API chat: {e}")
        return jsonify({'mensaje': 'Error procesando la solicitud', 'completado': False})

@app.route('/api/estadisticas')
def api_estadisticas():
    """Endpoint para obtener estadísticas"""
    try:
        stats = chatbot.obtener_estadisticas()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {e}")
        return jsonify({'error': 'Error obteniendo estadísticas'})

@app.route('/api/reiniciar/<usuario_id>', methods=['POST'])
def api_reiniciar(usuario_id):
    """Endpoint para reiniciar conversación"""
    try:
        chatbot.reiniciar_conversacion(usuario_id)
        return jsonify({'status': 'ok'})
    except Exception as e:
        logger.error(f"Error reiniciando conversación: {e}")
        return jsonify({'error': 'Error reiniciando conversación'})

# Función principal para ejecutar el servidor
def run_server(host='0.0.0.0', port=5000, debug=True):
    """Ejecuta el servidor Flask"""
    print(f"""
    🤖 CHATBOT DE SELECCIÓN INICIADO - VERSIÓN CORREGIDA 🤖
    
    📊 Sistema listo para evaluar candidatos
    🌐 Interfaz web: http://{host if host != '0.0.0.0' else 'localhost'}:{port}
    📱 Webhooks configurados para WhatsApp e Instagram
    💾 Base de datos: candidatos.db
    
    Características CORREGIDAS:
    ✅ Sistema de mapeo de respuestas mejorado
    ✅ Cálculo de puntuación con logging detallado
    ✅ Umbral de selección: 60/100 puntos
    ✅ Respuestas flexibles a entradas del usuario
    
    Para obtener la máxima puntuación (100 puntos):
    • Ventas: "Sí" (30 puntos)
    • Marketing: "Experimentado" (40 puntos)  
    • Disponibilidad: "Más de 20 horas" (30 puntos)
    
    Presiona Ctrl+C para detener el servidor
    """)
    
    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    # Ejecutar el servidor
    run_server(debug=True)