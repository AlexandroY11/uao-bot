from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
CORS(app)

# Variables desde .env
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message")

    if not user_message:
        return jsonify({"reply": "Mensaje vacío"}), 400

    try:
        # Enviar a n8n
        response = requests.post(
            N8N_WEBHOOK_URL,
            json={"message": user_message},
            timeout=10
        )

        response.raise_for_status()

        n8n_data = response.json()

        # Flexible por si n8n cambia estructura
        reply = (
            n8n_data.get("reply")
            or n8n_data.get("response")
            or n8n_data.get("output")
            or "Sin respuesta del bot"
        )

        return jsonify({"reply": reply})

    except requests.exceptions.RequestException as e:
        print("Error conectando con n8n:", e)
        return jsonify({
            "reply": "⚠️ Error conectando con el servicio de IA"
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)