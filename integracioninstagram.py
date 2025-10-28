# instagram_integration.py
from flask import Flask, request, jsonify
import requests
import os
from chatbot_seleccion import ChatbotSeleccion

app = Flask(__name__)
chatbot = ChatbotSeleccion()

# Configuración de Instagram Graph API
INSTAGRAM_TOKEN = os.getenv('INSTAGRAM_TOKEN')
INSTAGRAM_APP_SECRET = os.getenv('INSTAGRAM_APP_SECRET')

def enviar_mensaje_instagram(usuario_id: str, mensaje: str, opciones: list = None):
    """Envía un mensaje a través de Instagram Direct API"""
    url = f"https://graph.facebook.com/v17.0/me/messages"
    
    headers = {
        'Authorization': f'Bearer {INSTAGRAM_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    if opciones:
        # Crear mensaje con quick replies
        quick_replies = []
        for opcion in opciones:
            quick_replies.append({
                "content_type": "text",
                "title": opcion,
                "payload": opcion
            })
        
        payload = {
            "recipient": {"id": usuario_id},
            "message": {
                "text": mensaje,
                "quick_replies": quick_replies
            }
        }
    else:
        # Mensaje de texto simple
        payload = {
            "recipient": {"id": usuario_id},
            "message": {"text": mensaje}
        }
    
    response = requests.post(url, json=payload, headers=headers)
    return response.json()

@app.route('/webhook/instagram', methods=['GET', 'POST'])
def webhook_instagram():
    """Webhook para recibir mensajes de Instagram"""
    if request.method == 'GET':
        # Verificación del webhook
        verify_token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        if verify_token == os.getenv('INSTAGRAM_VERIFY_TOKEN'):
            return challenge
        return 'Token inválido', 403
    
    # Procesar mensajes entrantes
    data = request.get_json()
    
    try:
        if 'entry' in data:
            for entry in data['entry']:
                for messaging in entry.get('messaging', []):
                    if 'message' in messaging:
                        usuario_id = messaging['sender']['id']
                        texto = messaging['message']['text']
                        
                        # Procesar respuesta con el chatbot
                        respuesta = chatbot.procesar_respuesta(usuario_id, texto)
                        
                        # Enviar respuesta
                        enviar_mensaje_instagram(
                            usuario_id, 
                            respuesta['mensaje'],
                            respuesta.get('opciones')
                        )
    except Exception as e:
        print(f"Error procesando mensaje: {e}")
    
    return 'OK', 200