import os
import hashlib
import requests
import subprocess
import serial.tools.list_ports
import time

# ==============================
# CONFIGURATION
# ==============================

FIRMWARE_URL = "https://raw.githubusercontent.com/BaraketMariem/tp2-ota-esp8266/main/firmware/file.bin"

FIRMWARE_FILE = "file.bin"
HASH_FILE = "firmware.hash"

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

def download_firmware():
    try:
        print("\nTelechargement du firmware depuis GitHub...")
        print("URL :", FIRMWARE_URL)

        r = requests.get(FIRMWARE_URL, timeout=15)

        print("HTTP status:", r.status_code)

        if r.status_code != 200:
            print("Erreur HTTP :", r.status_code)
            return None

        if b"<html" in r.content.lower():
            print("Erreur : GitHub a retourne du HTML. Verifie le lien RAW.")
            return None

        with open(FIRMWARE_FILE, "wb") as f:
            f.write(r.content)

        print("Firmware sauvegarde :", FIRMWARE_FILE, "| Taille :", len(r.content), "octets")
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
    print("Systeme OTA basique demarre")

    install_esptool()
    esptool_path = get_esptool_path()

    if not esptool_path:
        print("Impossible de continuer sans esptool")
        return

    while True:
        print("\n==============================")
        print("Verification OTA basique")
        print("==============================")

        port = detect_com_port()

        if not port:
            print("Aucune carte detectee. Nouveau test dans 30 secondes.")
            time.sleep(CHECK_INTERVAL)
            continue

        firmware = download_firmware()

        if firmware is None:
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

        print("Nouveau firmware detecte")

        if flash_firmware(esptool_path, port):
            save_hash(new_hash)
            print("Mise a jour OTA reussie")
        else:
            print("Echec du flash")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
