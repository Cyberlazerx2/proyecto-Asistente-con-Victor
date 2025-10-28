# whatsapp_integration.py
from flask import Flask, request, jsonify
import requests
import os
from chatbot_seleccion import ChatbotSeleccion

app = Flask(__name__)
chatbot = ChatbotSeleccion()

# Configuración de WhatsApp Business API
WHATSAPP_TOKEN = os.getenv('WHATSAPP_TOKEN')
WHATSAPP_VERIFY_TOKEN = os.getenv('WHATSAPP_VERIFY_TOKEN')

def enviar_mensaje_whatsapp(numero: str, mensaje: str, opciones: list = None):
    """Envía un mensaje a través de WhatsApp Business API"""
    url = f"https://graph.facebook.com/v17.0/{os.getenv('WHATSAPP_PHONE_ID')}/messages"
    
    headers = {
        'Authorization': f'Bearer {WHATSAPP_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    if opciones:
        # Crear mensaje con botones
        buttons = []
        for opcion in opciones:
            buttons.append({
                "type": "reply",
                "reply": {
                    "id": f"btn_{opcion}",
                    "title": opcion
                }
            })
        
        payload = {
            "messaging_product": "whatsapp",
            "to": numero,
            "type": "interactive",
            "interactive": {
                "type": "button",
                "body": {"text": mensaje},
                "action": {"buttons": buttons}
            }
        }
    else:
        # Mensaje de texto simple
        payload = {
            "messaging_product": "whatsapp",
            "to": numero,
            "type": "text",
            "text": {"body": mensaje}
        }
    
    response = requests.post(url, json=payload, headers=headers)
    return response.json()

@app.route('/webhook/whatsapp', methods=['GET', 'POST'])
def webhook_whatsapp():
    """Webhook para recibir mensajes de WhatsApp"""
    if request.method == 'GET':
        # Verificación del webhook
        verify_token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        if verify_token == WHATSAPP_VERIFY_TOKEN:
            return challenge
        return 'Token inválido', 403
    
    # Procesar mensajes entrantes
    data = request.get_json()
    
    try:
        if 'entry' in data:
            for entry in data['entry']:
                for change in entry.get('changes', []):
                    if 'messages' in change['value']:
                        message = change['value']['messages'][0]
                        usuario_id = message['from']
                        texto = message['text']['body']
                        
                        # Procesar respuesta con el chatbot
                        respuesta = chatbot.procesar_respuesta(usuario_id, texto)
                        
                        # Enviar respuesta
                        enviar_mensaje_whatsapp(
                            usuario_id, 
                            respuesta['mensaje'],
                            respuesta.get('opciones')
                        )
    except Exception as e:
        print(f"Error procesando mensaje: {e}")
    
    return 'OK', 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)