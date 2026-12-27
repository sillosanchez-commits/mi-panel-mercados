# -*- coding: utf-8 -*-
"""Ayuda a encontrar tu TELEGRAM_CHAT_ID.

1. Escríbele cualquier mensaje a tu bot en Telegram (por ejemplo "hola").
2. Ejecuta:  python obtener_chat_id.py
3. Pega el token de tu bot cuando lo pida. El programa te mostrará tu chat_id.
"""
import getpass
import requests

token = getpass.getpass("Pega el token de tu bot (no se mostrará): ").strip()
r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=30).json()
if not r.get("ok"):
    print("El token no es válido:", r.get("description"))
else:
    chats = {u["message"]["chat"]["id"]: u["message"]["chat"].get("first_name", "")
             for u in r["result"] if "message" in u}
    if not chats:
        print("No hay mensajes. Escríbele algo a tu bot en Telegram y vuelve a ejecutar esto.")
    for cid, nombre in chats.items():
        print(f"Tu TELEGRAM_CHAT_ID es: {cid}  ({nombre})")
