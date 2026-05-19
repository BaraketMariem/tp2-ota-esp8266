"""
OvA.py
Serveur de mise à jour Over-The-Air (OTA) basique.
"""

from flask import Flask, send_file, request, jsonify
import os

app = Flask(__name__)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
FIRMWARE_DIR = os.path.join(OUTPUT_DIR, "firmware")
FIRMWARE_FILE = os.path.join(FIRMWARE_DIR, "file.bin")

@app.route('/')
def index():
    return "Serveur OTA basique actif. Utilisez /update pour récupérer le firmware."

@app.route('/update', methods=['GET'])
def update():
    """Endpoint pour télécharger le firmware."""
    if os.path.exists(FIRMWARE_FILE):
        print(f"[OTA] Envoi du firmware à {request.remote_addr}")
        return send_file(FIRMWARE_FILE, as_attachment=True)
    else:
        return jsonify({"error": "Firmware non trouvé"}), 404

if __name__ == '__main__':
    print(f"=== Démarrage du serveur OTA (Basique) ===")
    print(f"Firmware attendu à : {FIRMWARE_FILE}")
    app.run(host='0.0.0.0', port=5000)
