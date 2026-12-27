# -*- coding: utf-8 -*-
"""Configuración de la plataforma. Puedes editar esta lista para agregar o quitar activos.

ticker: símbolo en Yahoo Finance (de donde se descargan los datos)
mt5:    nombre habitual del símbolo en MetaTrader 5 (puede variar según tu bróker)
"""

# Zona horaria en la que quieres ver las horas en los mensajes de Telegram.
# Ejemplos: "America/Mexico_City", "America/Bogota", "America/Lima",
# "America/Argentina/Buenos_Aires", "America/Santiago", "Europe/Madrid"
ZONA_HORARIA = "America/Guayaquil"  # Ecuador

# Saldo de tu cuenta demo (solo se usa para explicar la regla del 1 % de riesgo)
SALDO_DEMO = 10000

ACTIVOS = [
    # Metales
    {"ticker": "GC=F", "mt5": "XAUUSD", "nombre": "Oro", "tipo": "Metales"},
    {"ticker": "SI=F", "mt5": "XAGUSD", "nombre": "Plata", "tipo": "Metales"},
    # Índices
    {"ticker": "^GSPC", "mt5": "US500", "nombre": "S&P 500", "tipo": "Índices"},
    {"ticker": "^IXIC", "mt5": "USTEC / NAS100", "nombre": "Nasdaq", "tipo": "Índices"},
    {"ticker": "^DJI", "mt5": "US30", "nombre": "Dow Jones", "tipo": "Índices"},
    # Acciones
    {"ticker": "AAPL", "mt5": "AAPL", "nombre": "Apple", "tipo": "Acciones"},
    {"ticker": "NVDA", "mt5": "NVDA", "nombre": "Nvidia", "tipo": "Acciones"},
    {"ticker": "TSLA", "mt5": "TSLA", "nombre": "Tesla", "tipo": "Acciones"},
    {"ticker": "MSFT", "mt5": "MSFT", "nombre": "Microsoft", "tipo": "Acciones"},
    {"ticker": "AMZN", "mt5": "AMZN", "nombre": "Amazon", "tipo": "Acciones"},
    # Divisas
    {"ticker": "EURUSD=X", "mt5": "EURUSD", "nombre": "Euro / Dólar", "tipo": "Divisas"},
    {"ticker": "GBPUSD=X", "mt5": "GBPUSD", "nombre": "Libra / Dólar", "tipo": "Divisas"},
    {"ticker": "USDJPY=X", "mt5": "USDJPY", "nombre": "Dólar / Yen", "tipo": "Divisas"},
    # Cripto
    {"ticker": "BTC-USD", "mt5": "BTCUSD", "nombre": "Bitcoin", "tipo": "Cripto"},
    {"ticker": "ETH-USD", "mt5": "ETHUSD", "nombre": "Ethereum", "tipo": "Cripto"},
]
