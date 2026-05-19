"""
OvA_with_sign.py
Serveur de mise à jour Over-The-Air (OTA) avec vérification de signature numérique.
"""

from flask import Flask, send_file, request, jsonify
import os

app = Flask(__name__)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
FIRMWARE_DIR = os.path.join(OUTPUT_DIR, "firmware")
FIRMWARE_FILE = os.path.join(FIRMWARE_DIR, "file.bin")
SIGNATURE_FILE = os.path.join(FIRMWARE_DIR, "signature.sig")
PUBLIC_KEY_FILE = os.path.join(OUTPUT_DIR, "public_key.pem")

@app.route('/')
def index():
    return "Serveur OTA Sécurisé actif. Endpoints: /update/firmware, /update/signature, /update/pubkey"

@app.route('/update/firmware', methods=['GET'])
def get_firmware():
    """Endpoint pour télécharger le firmware."""
    if os.path.exists(FIRMWARE_FILE):
        print(f"[OTA-SECURE] Envoi du firmware à {request.remote_addr}")
        return send_file(FIRMWARE_FILE, as_attachment=True)
    else:
        return jsonify({"error": "Firmware non trouvé"}), 404

@app.route('/update/signature', methods=['GET'])
def get_signature():
    """Endpoint pour télécharger la signature du firmware."""
    if os.path.exists(SIGNATURE_FILE):
        print(f"[OTA-SECURE] Envoi de la signature à {request.remote_addr}")
        return send_file(SIGNATURE_FILE, as_attachment=True)
    else:
        return jsonify({"error": "Signature non trouvée"}), 404

@app.route('/update/pubkey', methods=['GET'])
def get_pubkey():
    """Endpoint pour télécharger la clé publique."""
    if os.path.exists(PUBLIC_KEY_FILE):
        print(f"[OTA-SECURE] Envoi de la clé publique à {request.remote_addr}")
        return send_file(PUBLIC_KEY_FILE, as_attachment=True)
    else:
        return jsonify({"error": "Clé publique non trouvée"}), 404

if __name__ == '__main__':
    print(f"=== Démarrage du serveur OTA Sécurisé ===")
    print(f"Firmware: {FIRMWARE_FILE}")
    print(f"Signature: {SIGNATURE_FILE}")
    print(f"Pub Key: {PUBLIC_KEY_FILE}")
    app.run(host='0.0.0.0', port=5000)
