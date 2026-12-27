# -*- coding: utf-8 -*-
"""Descarga precios y calcula indicadores técnicos con explicaciones para aprender.

IMPORTANTE: es material educativo para practicar en cuenta DEMO.
No es asesoría financiera ni una recomendación de inversión.
"""
import math
import pandas as pd
import yfinance as yf

from config import ACTIVOS, SALDO_DEMO


def _num(x, d=4):
    try:
        x = float(x)
        return None if math.isnan(x) or math.isinf(x) else round(x, d)
    except (TypeError, ValueError):
        return None


def descargar(tickers):
    """Devuelve {ticker: DataFrame diario de ~1 año}."""
    datos = yf.download(tickers, period="1y", interval="1d", group_by="ticker",
                        auto_adjust=False, progress=False, threads=True)
    salida = {}
    for t in tickers:
        try:
            df = datos[t].dropna(subset=["Close"])
            if len(df) >= 60:
                salida[t] = df
        except KeyError:
            pass
    return salida


def rsi(cierre, n=14):
    delta = cierre.diff()
    sube = delta.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    baja = (-delta.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = sube / baja.replace(0, 1e-12)
    return 100 - 100 / (1 + rs)


def atr(df, n=14):
    prev = df["Close"].shift()
    tr = pd.concat([df["High"] - df["Low"], (df["High"] - prev).abs(),
                    (df["Low"] - prev).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def decimales(precio):
    if precio < 5:
        return 5
    if precio < 200:
        return 3
    return 2


def analizar_activo(info, df):
    c = df["Close"]
    precio = float(c.iloc[-1])
    sma20 = c.rolling(20).mean()
    sma50 = c.rolling(50).mean()
    r = rsi(c)
    ema12, ema26 = c.ewm(span=12, adjust=False).mean(), c.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    hist = macd - macd.ewm(span=9, adjust=False).mean()
    a = atr(df)

    s20, s50, rv = float(sma20.iloc[-1]), float(sma50.iloc[-1]), float(r.iloc[-1])
    h, h_prev, av = float(hist.iloc[-1]), float(hist.iloc[-2]), float(a.iloc[-1])

    def cambio(n):
        return _num((precio / float(c.iloc[-1 - n]) - 1) * 100, 2) if len(c) > n else None

    puntos, razones = 0, []

    # 1) Tendencia con medias móviles
    if precio > s50 and s20 > s50:
        puntos += 1
        razones.append(("+", "Tendencia alcista",
                        "El precio está por encima de la media de 50 días y la media de 20 va por encima de la de 50. "
                        "Operar a favor de la tendencia suele ser más seguro."))
    elif precio < s50 and s20 < s50:
        puntos -= 1
        razones.append(("-", "Tendencia bajista",
                        "El precio está por debajo de la media de 50 días y la de 20 va por debajo de la de 50. "
                        "Los vendedores dominan."))
    else:
        razones.append(("=", "Tendencia mixta",
                        "Las medias móviles no coinciden: el mercado no tiene una dirección clara."))

    # 2) RSI
    if rv < 30:
        puntos += 1
        razones.append(("+", f"RSI en sobreventa ({rv:.0f})",
                        "El RSI por debajo de 30 indica que bajó muy rápido; a menudo hay un rebote. "
                        "Ojo: en tendencias fuertes puede seguir bajando."))
    elif rv > 70:
        puntos -= 1
        razones.append(("-", f"RSI en sobrecompra ({rv:.0f})",
                        "El RSI por encima de 70 indica que subió muy rápido; es común una corrección."))
    elif rv >= 50:
        razones.append(("=", f"RSI neutral-fuerte ({rv:.0f})",
                        "Entre 50 y 70: hay fuerza compradora sin estar en exceso."))
    else:
        razones.append(("=", f"RSI neutral-débil ({rv:.0f})",
                        "Entre 30 y 50: hay algo de debilidad, sin llegar a sobreventa."))

    # 3) MACD (impulso)
    if h > 0 and h > h_prev:
        puntos += 1
        razones.append(("+", "MACD con impulso alcista",
                        "El histograma del MACD es positivo y está creciendo: el impulso comprador aumenta."))
    elif h < 0 and h < h_prev:
        puntos -= 1
        razones.append(("-", "MACD con impulso bajista",
                        "El histograma del MACD es negativo y cada vez más bajo: el impulso vendedor aumenta."))
    else:
        razones.append(("=", "MACD perdiendo fuerza",
                        "El impulso se está frenando; puede anticipar una pausa o un cambio de dirección."))

    # 4) Momento de la última semana
    c5 = cambio(5) or 0
    if c5 > 1.5:
        puntos += 1
        razones.append(("+", f"Subió {c5:.1f} % en 5 días", "Buen momento reciente de subida."))
    elif c5 < -1.5:
        puntos -= 1
        razones.append(("-", f"Bajó {abs(c5):.1f} % en 5 días", "Presión vendedora reciente."))

    dec = decimales(precio)
    riesgo = 1.5 * av
    if puntos >= 2:
        senal = "COMPRA"
        sl, tp = precio - riesgo, precio + 2 * riesgo
    elif puntos <= -2:
        senal = "VENTA"
        sl, tp = precio + riesgo, precio - 2 * riesgo
    else:
        senal = "ESPERAR"
        sl = tp = None

    if senal == "ESPERAR":
        leccion = ("Las señales se contradicen. Una de las lecciones más importantes del trading es que "
                   "no operar también es una decisión: espera a que varios indicadores coincidan.")
    else:
        leccion = (f"Practica en tu demo: entrada cerca de {precio:.{dec}f}, stop loss en {sl:.{dec}f} y take profit en "
                   f"{tp:.{dec}f}. El stop está a 1,5 veces la volatilidad diaria (ATR) y el objetivo al doble: "
                   f"arriesgas 1 para intentar ganar 2. Con un saldo demo de {SALDO_DEMO:,} arriesga como máximo el 1 % "
                   f"({SALDO_DEMO * 0.01:,.0f}) ajustando el tamaño del lote.").replace(",", ".")

    historial = [[i.strftime("%Y-%m-%d"), _num(v, dec)] for i, v in c.tail(120).items()]

    return {
        "id": info["ticker"], "nombre": info["nombre"], "mt5": info["mt5"], "tipo": info["tipo"],
        "precio": _num(precio, dec), "decimales": dec,
        "cambio_dia": cambio(1), "cambio_semana": cambio(5), "cambio_mes": cambio(21),
        "rsi": _num(rv, 1), "sma20": _num(s20, dec), "sma50": _num(s50, dec),
        "macd_hist": _num(h, 6), "atr": _num(av, dec),
        "senal": senal, "puntaje": puntos,
        "sl": _num(sl, dec), "tp": _num(tp, dec),
        "razones": [{"tipo": t, "titulo": ti, "texto": tx} for t, ti, tx in razones],
        "leccion": leccion,
        "fecha_dato": c.index[-1].strftime("%Y-%m-%d"),
        "historial": historial,
    }


def analizar_todo():
    tickers = [a["ticker"] for a in ACTIVOS]
    datos = descargar(tickers)
    resultados = []
    for info in ACTIVOS:
        df = datos.get(info["ticker"])
        if df is None:
            print(f"Sin datos para {info['ticker']}")
            continue
        try:
            resultados.append(analizar_activo(info, df))
        except Exception as e:  # un activo con error no debe romper el resto
            print(f"Error analizando {info['ticker']}: {e}")
    return resultados
