# TP2 OTA ESP8266

Ce projet implémente un système de mise à jour Over-The-Air (OTA) pour ESP8266 avec et sans signature numérique (sécurisé vs non-sécurisé).

## Structure du projet

```text
TP2_OTA_ESP8266/
│
├── firmware/
│   ├── file.bin                # Fichier binaire du firmware pour l'ESP8266
│   ├── signature.sig           # Signature numérique du firmware
│
├── OvA.py                      # Serveur OTA basique
├── OvA_with_sign.py            # Serveur OTA sécurisé (distribue le firmware, la signature et la clé publique)
├── public_private_key.py       # Script pour générer les clés RSA (publique/privée)
├── signature_digitale.py       # Script pour signer le firmware et vérifier la signature
│
└── README.md                   # Ce fichier
```

## Utilisation

1. **Génération des clés** :
   Exécutez `python public_private_key.py` pour générer `private_key.pem` et `public_key.pem`.

2. **Signature du firmware** :
   Placez votre binaire dans `firmware/file.bin`.
   Exécutez `python signature_digitale.py` pour générer `firmware/signature.sig`.

3. **Lancement du serveur OTA** :
   - Pour l'OTA basique : `python OvA.py`
   - Pour l'OTA sécurisé : `python OvA_with_sign.py`

## Dépendances (Serveur)
- `cryptography`
- `Flask`

Installez les dépendances avec :
```bash
pip install cryptography flask
```
