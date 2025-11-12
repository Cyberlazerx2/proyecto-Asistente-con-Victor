# chatbot_seleccion.py
import json
import datetime
from typing import Dict, List, Any
import logging

class Candidato:
    def __init__(self, identificacion: str):
        self.identificacion = identificacion
        self.respuestas = {}
        self.puntuacion = 0
        self.fecha_registro = datetime.datetime.now()
        self.estado = "en_proceso"
    
    def agregar_respuesta(self, pregunta: str, respuesta: Any):
        self.respuestas[pregunta] = respuesta
        self.calcular_puntuacion()
    
    def calcular_puntuacion(self):
        """Calcula la puntuación basada en las respuestas"""
        self.puntuacion = 0
        
        # Experiencia en ventas
        if self.respuestas.get('experiencia_ventas') == 'si':
            self.puntuacion += 30
        elif self.respuestas.get('experiencia_ventas') == 'no':
            self.puntuacion += 10
        
        # Experiencia marketing digital
        if self.respuestas.get('experiencia_marketing') == 'experimentado':
            self.puntuacion += 40
        elif self.respuestas.get('experiencia_marketing') == 'principiante':
            self.puntuacion += 20
        elif self.respuestas.get('experiencia_marketing') == 'primera_vez':
            self.puntuacion += 5
        
        # Disponibilidad aprendizaje
        disp = self.respuestas.get('disponibilidad_aprendizaje')
        if disp == 'mas_20_horas':
            self.puntuacion += 30
        elif disp == '10_20_horas':
            self.puntuacion += 20
        elif disp == 'menos_10_horas':
            self.puntuacion += 10
    
    def es_apto(self) -> bool:
        """Determina si el candidato es apto basado en la puntuación"""
        return self.puntuacion >= 60

class ChatbotSeleccion:
    def __init__(self):
        self.candidatos = {}
        self.estados_conversacion = {}
        self.preguntas = self._inicializar_preguntas()
        self.logger = self._configurar_logging()
    
    def _configurar_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('chatbot_seleccion.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def _inicializar_preguntas(self) -> Dict[str, Dict]:
        return {
            'identificacion': {
                'pregunta': "¡Bienvenido al proceso de selección! Por favor, ingresa tu número de identificación:",
                'tipo': 'texto'
            },
            'experiencia_ventas': {
                'pregunta': "¿Has tenido experiencia en ventas y atención al cliente?",
                'opciones': ['Sí', 'No', 'Poca experiencia'],
                'tipo': 'opciones',
                'pregunta_contraria': "¿Qué tan cómodo te sientes interactuando con clientes potencialmente difíciles?"
            },
            'experiencia_marketing': {
                'pregunta': "¿Has tenido experiencia en marketing digital o es tu primera vez postulándote a este tipo de trabajo?",
                'opciones': ['Experimentado', 'Principiante', 'Primera vez'],
                'tipo': 'opciones',
                'pregunta_contraria': "¿Qué estrategias de marketing digital conoces y cómo las aplicarías?"
            },
            'disponibilidad_aprendizaje': {
                'pregunta': "¿Cuántas horas semanales puedes dedicar al aprendizaje y capacitación?",
                'opciones': ['Menos de 10 horas', '10-20 horas', 'Más de 20 horas'],
                'tipo': 'opciones',
                'pregunta_contraria': "¿Cómo planeas organizar tu tiempo para el aprendizaje continuo?"
            }
        }
    
    def iniciar_proceso(self, usuario_id: str) -> str:
        """Inicia el proceso de selección para un usuario"""
        self.estados_conversacion[usuario_id] = {
            'paso_actual': 'identificacion',
            'completado': False
        }
        return self.preguntas['identificacion']['pregunta']
    
    def procesar_respuesta(self, usuario_id: str, respuesta: str) -> Dict[str, Any]:
        """Procesa la respuesta del usuario y devuelve la siguiente pregunta o resultado"""
        if usuario_id not in self.estados_conversacion:
            return {'mensaje': self.iniciar_proceso(usuario_id)}
        
        estado = self.estados_conversacion[usuario_id]
        paso_actual = estado['paso_actual']
        
        # Guardar respuesta
        if paso_actual == 'identificacion':
            candidato = Candidato(respuesta)
            self.candidatos[usuario_id] = candidato
            estado['paso_actual'] = 'experiencia_ventas'
            siguiente_pregunta = self.preguntas['experiencia_ventas']['pregunta']
            opciones = self.preguntas['experiencia_ventas'].get('opciones', [])
        else:
            # Procesar respuestas de preguntas con opciones
            candidato = self.candidatos[usuario_id]
            pregunta_actual = self.preguntas[paso_actual]
            
            # Mapear respuesta a formato interno
            respuesta_mapeada = self._mapear_respuesta(respuesta, pregunta_actual['opciones'])
            candidato.agregar_respuesta(paso_actual, respuesta_mapeada)
            
            # Obtener siguiente paso
            siguiente_paso = self._obtener_siguiente_paso(paso_actual)
            
            if siguiente_paso:
                estado['paso_actual'] = siguiente_paso
                siguiente_pregunta = self.preguntas[siguiente_paso]['pregunta']
                opciones = self.preguntas[siguiente_paso].get('opciones', [])
            else:
                # Proceso completado
                estado['completado'] = True
                return self._generar_resultado_final(usuario_id)
        
        respuesta = {
            'mensaje': siguiente_pregunta,
            'opciones': opciones if opciones else None,
            'completado': False
        }
        
        return respuesta
    
    def _mapear_respuesta(self, respuesta: str, opciones: List[str]) -> str:
        """Mapea la respuesta del usuario al formato interno"""
        respuesta_lower = respuesta.lower()
        
        # Mapeo de respuestas comunes
        mapeos = {
            'si': 'si', 'sí': 'si', 'yes': 'si',
            'no': 'no', 'not': 'no',
            'experimentado': 'experimentado', 'experto': 'experimentado',
            'principiante': 'principiante', 'intermedio': 'principiante',
            'primera vez': 'primera_vez', 'nuevo': 'primera_vez',
            'menos de 10 horas': 'menos_10_horas',
            '10-20 horas': '10_20_horas',
            'más de 20 horas': 'mas_20_horas', 'mas de 20 horas': 'mas_20_horas'
        }
        
        for clave, valor in mapeos.items():
            if clave in respuesta_lower:
                return valor
        
        # Si no hay match, buscar en opciones
        for opcion in opciones:
            if opcion.lower() in respuesta_lower:
                return self._normalizar_opcion(opcion)
        
        return respuesta_lower
    
    def _normalizar_opcion(self, opcion: str) -> str:
        """Normaliza las opciones para almacenamiento interno"""
        normalizaciones = {
            'Sí': 'si',
            'No': 'no',
            'Experimentado': 'experimentado',
            'Principiante': 'principiante',
            'Primera vez': 'primera_vez',
            'Menos de 10 horas': 'menos_10_horas',
            '10-20 horas': '10_20_horas',
            'Más de 20 horas': 'mas_20_horas'
        }
        return normalizaciones.get(opcion, opcion.lower())
    
    def _obtener_siguiente_paso(self, paso_actual: str) -> str:
        """Determina el siguiente paso en el proceso"""
        pasos = list(self.preguntas.keys())
        indice_actual = pasos.index(paso_actual)
        
        if indice_actual + 1 < len(pasos):
            return pasos[indice_actual + 1]
        return None
    
    def _generar_resultado_final(self, usuario_id: str) -> Dict[str, Any]:
        """Genera el resultado final del proceso de selección"""
        candidato = self.candidatos[usuario_id]
        
        if candidato.es_apto():
            mensaje = f"""
            ✅ ¡Felicidades {candidato.identificacion}!
            
            Tu perfil ha sido seleccionado para la siguiente fase.
            Puntuación obtenida: {candidato.puntuacion}/100
            
            Un reclutador se contactará contigo pronto.
            """
            candidato.estado = "seleccionado"
        else:
            mensaje = f"""
            ❌ Gracias por participar {candidato.identificacion}
            
            Lamentablemente no cumples con los requisitos mínimos.
            Puntuación obtenida: {candidato.puntuacion}/100
            
            Te animamos a seguir desarrollando tus habilidades.
            """
            candidato.estado = "rechazado"
        
        self.logger.info(f"Candidato {candidato.identificacion} - Puntuación: {candidato.puntuacion} - Estado: {candidato.estado}")
        
        return {
            'mensaje': mensaje,
            'puntuacion': candidato.puntuacion,
            'estado': candidato.estado,
            'completado': True
        }
    
    def obtener_estadisticas(self) -> Dict[str, Any]:
        """Obtiene estadísticas del proceso de selección"""
        total = len(self.candidatos)
        seleccionados = sum(1 for c in self.candidatos.values() if c.estado == "seleccionado")
        rechazados = sum(1 for c in self.candidatos.values() if c.estado == "rechazado")
        
        return {
            'total_candidatos': total,
            'seleccionados': seleccionados,
            'rechazados': rechazados,
            'tasa_seleccion': (seleccionados / total * 100) if total > 0 else 0
        }