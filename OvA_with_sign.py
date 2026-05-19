import os
import hashlib
import requests
import subprocess
import serial.tools.list_ports
import time

from ecdsa import VerifyingKey

# ==============================
# CONFIGURATION
# ==============================

FIRMWARE_URL = "https://raw.githubusercontent.com/BaraketMariem/tp2-ota-esp8266/main/firmware/file.bin"
SIGNATURE_URL = "https://raw.githubusercontent.com/BaraketMariem/tp2-ota-esp8266/main/firmware/signature.sig"

FIRMWARE_FILE = "file.bin"
SIGNATURE_FILE = "signature.sig"
HASH_FILE = "firmware.hash"
PUBLIC_KEY_FILE = "public_key.pem"

CHECK_INTERVAL = 30


# ==============================
# DETECTION ESP8266
# ==============================

def detect_com_port():
    print("Recherche de l'ESP8266...")

    ports = serial.tools.list_ports.comports()

    for p in ports:
        if "USB" in p.description or "UART" in p.description or "CH340" in p.description:
            print("ESP8266 trouve sur", p.device)
            return p.device

    print("ESP8266 non detecte")
    return None


# ==============================
# DOWNLOAD
# ==============================

def download(url, filename):
    try:
        print("\nTelechargement :", url)

        r = requests.get(url, timeout=15)

        print("HTTP status:", r.status_code)

        if r.status_code != 200:
            print("Erreur HTTP :", r.status_code)
            return None

        if b"<html" in r.content.lower():
            print("Erreur : GitHub a retourne du HTML. Verifie le lien RAW.")
            return None

        with open(filename, "wb") as f:
            f.write(r.content)

        print("Fichier sauvegarde :", filename, "| Taille :", len(r.content), "octets")
        return r.content

    except Exception as e:
        print("Erreur telechargement :", e)
        return None


# ==============================
# HASH
# ==============================

def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_hash():
    if not os.path.exists(HASH_FILE):
        return None

    with open(HASH_FILE, "r") as f:
        return f.read().strip()


def save_hash(h):
    with open(HASH_FILE, "w") as f:
        f.write(h)


# ==============================
# SIGNATURE
# ==============================

def verify_signature(firmware, signature):
    try:
        with open(PUBLIC_KEY_FILE, "rb") as f:
            public_key = VerifyingKey.from_pem(f.read())

        firmware_hash = hashlib.sha256(firmware).digest()

        return public_key.verify(signature, firmware_hash)

    except Exception as e:
        print("Erreur signature :", e)
        return False


# ==============================
# ESPTOOL
# ==============================

def get_esptool_path():
    try:
        result = subprocess.run(["where", "esptool.exe"], capture_output=True, text=True)

        if result.returncode == 0:
            return result.stdout.splitlines()[0]

        print("esptool.exe introuvable")
        return None

    except Exception as e:
        print("Erreur esptool :", e)
        return None


def install_esptool():
    try:
        subprocess.run(["esptool.exe", "--help"], capture_output=True)
        print("esptool est pret")
    except Exception:
        print("Installation de esptool...")
        subprocess.run(["pip", "install", "esptool"])


# ==============================
# FLASH
# ==============================

def flash_firmware(esptool_path, port):
    print("Flash du firmware sur ESP8266...")

    cmd = [
        esptool_path,
        "--chip", "esp8266",
        "--port", port,
        "--baud", "460800",
        "write_flash",
        "0x00000",
        FIRMWARE_FILE
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    print(result.stdout)
    print(result.stderr)

    return result.returncode == 0


# ==============================
# MAIN
# ==============================

def main():
    print("Systeme OTA securise demarre")

    install_esptool()
    esptool_path = get_esptool_path()

    if not esptool_path:
        print("Impossible de continuer sans esptool")
        return

    while True:
        print("\n==============================")
        print("Verification OTA securisee")
        print("==============================")

        port = detect_com_port()

        if not port:
            print("Aucune carte detectee. Nouveau test dans 30 secondes.")
            time.sleep(CHECK_INTERVAL)
            continue

        firmware = download(FIRMWARE_URL, FIRMWARE_FILE)
        signature = download(SIGNATURE_URL, SIGNATURE_FILE)

        if firmware is None or signature is None:
            print("Telechargement echoue")
            time.sleep(CHECK_INTERVAL)
            continue

        new_hash = sha256(firmware)
        old_hash = load_hash()

        print("Ancien hash :", old_hash)
        print("Nouveau hash :", new_hash)

        if new_hash == old_hash:
            print("Aucune mise a jour necessaire")
            time.sleep(CHECK_INTERVAL)
            continue

        print("Verification de la signature...")

        if not verify_signature(firmware, signature):
            print("SIGNATURE INVALIDE : mise a jour bloquee")
            time.sleep(CHECK_INTERVAL)
            continue

        print("Signature valide")

        if flash_firmware(esptool_path, port):
            save_hash(new_hash)
            print("Mise a jour securisee reussie")
        else:
            print("Echec du flash")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
