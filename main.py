# -*- coding: utf-8 -*-
"""Ejecuta el análisis, actualiza la página web y envía avisos a Telegram.

Uso:
  python main.py                    -> ejecución normal (la usa la nube cada 30 min)
  python main.py --sin-telegram     -> solo imprime los mensajes en pantalla
  python main.py --forzar apertura  -> envía el resumen de apertura ahora (también: cierre, resumen)
  python main.py --prueba           -> envía un mensaje de prueba a Telegram
"""
import argparse
import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

from analisis import analizar_todo
from config import ZONA_HORARIA

BASE = Path(__file__).parent
ARCHIVO_DATOS = BASE / "docs" / "data.json"
ARCHIVO_ESTADO = BASE / "estado.json"
NY = ZoneInfo("America/New_York")
LOCAL = ZoneInfo(ZONA_HORARIA)
URL_PAGINA = os.environ.get("URL_PAGINA", "")

# Feriados de la bolsa de Nueva York (NYSE)
FERIADOS = {
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19",
    "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
    "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
}
AVISO_LEGAL = "<i>Educativo, solo para cuenta demo. No es asesoría financiera.</i>"


# ---------- Telegram ----------
def enviar_telegram(texto, sin_telegram=False):
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if sin_telegram or not token or not chat:
        print("\n----- MENSAJE (no enviado) -----\n" + texto + "\n--------------------------------")
        return
    partes, actual = [], ""
    for bloque in texto.split("\n\n"):
        if len(actual) + len(bloque) > 3800:
            partes.append(actual)
            actual = ""
        actual += bloque + "\n\n"
    partes.append(actual)
    for p in partes:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=30, json={
            "chat_id": chat, "text": p.strip(), "parse_mode": "HTML", "disable_web_page_preview": True})
        if not r.ok:
            print("Error de Telegram:", r.status_code, r.text)


# ---------- Formato ----------
def e(x):
    return html.escape(str(x))


def pct(v):
    return "s/d" if v is None else f"{v:+.2f} %"


def flecha(v):
    return "▲" if (v or 0) > 0 else ("▼" if (v or 0) < 0 else "•")


def bloque_senal(a):
    d = a["decimales"]
    icono = "🟢" if a["senal"] == "COMPRA" else "🔴"
    lineas = [f"{icono} <b>{e(a['nombre'])}</b> ({e(a['mt5'])}): posible <b>{a['senal']}</b> en demo",
              f"Precio {a['precio']:.{d}f} · SL {a['sl']:.{d}f} · TP {a['tp']:.{d}f}",
              "<b>Por qué:</b>"]
    for r in a["razones"]:
        if r["tipo"] != "=":
            lineas.append(f"  {'✅' if r['tipo'] == '+' else '⚠️'} {e(r['titulo'])}: {e(r['texto'])}")
    return "\n".join(lineas)


def ranking(activos, n=5):
    orden = sorted([a for a in activos if a["cambio_dia"] is not None], key=lambda a: a["cambio_dia"], reverse=True)
    mejores = "\n".join(f"  {flecha(a['cambio_dia'])} {e(a['nombre'])}: {pct(a['cambio_dia'])}" for a in orden[:n])
    peores = "\n".join(f"  {flecha(a['cambio_dia'])} {e(a['nombre'])}: {pct(a['cambio_dia'])}" for a in orden[-3:][::-1])
    return mejores, peores


def por_tipo(activos):
    grupos = {}
    for a in activos:
        if a["cambio_dia"] is not None:
            grupos.setdefault(a["tipo"], []).append(a["cambio_dia"])
    medias = sorted(((t, sum(v) / len(v)) for t, v in grupos.items()), key=lambda x: x[1], reverse=True)
    return "\n".join(f"  {flecha(m)} {e(t)}: {pct(m)} de media" for t, m in medias)


def mensaje_resumen(titulo, activos, ahora_local):
    mejores, peores = ranking(activos)
    senales = [a for a in activos if a["senal"] != "ESPERAR"]
    senales.sort(key=lambda a: abs(a["puntaje"]), reverse=True)
    partes = [
        f"<b>{titulo}</b>\n{ahora_local:%d/%m/%Y %H:%M} ({e(ZONA_HORARIA)})",
        f"<b>Qué va mejor hoy</b>\n{mejores}",
        f"<b>Qué va peor</b>\n{peores}",
        f"<b>Por tipo de mercado</b>\n{por_tipo(activos)}",
    ]
    if senales:
        partes.append(f"<b>Posibilidades para practicar ({len(senales)})</b>")
        partes += [bloque_senal(a) for a in senales[:6]]
    else:
        partes.append("<b>Sin señales claras.</b> Hoy los indicadores no coinciden: buen día para observar y aprender.")
    partes.append("<b>Lección:</b> nunca abras una operación sin stop loss y no arriesgues más del 1 % del saldo por operación.")
    if URL_PAGINA:
        partes.append(f"📊 Ver panel completo: {URL_PAGINA}")
    partes.append(AVISO_LEGAL)
    return "\n\n".join(partes)


# ---------- Estado ----------
def leer_estado():
    try:
        return json.loads(ARCHIVO_ESTADO.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def guardar_estado(estado):
    ARCHIVO_ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")


def estado_mercado(ahora_ny):
    hoy = ahora_ny.strftime("%Y-%m-%d")
    if ahora_ny.weekday() >= 5 or hoy in FERIADOS:
        return "cerrado (fin de semana o feriado)"
    minutos = ahora_ny.hour * 60 + ahora_ny.minute
    if minutos < 9 * 60 + 30:
        return "antes de la apertura"
    if minutos < 16 * 60:
        return "abierto"
    return "cerrado"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-telegram", action="store_true")
    ap.add_argument("--forzar", choices=["apertura", "cierre", "resumen"])
    ap.add_argument("--prueba", action="store_true")
    args = ap.parse_args()

    if args.prueba:
        enviar_telegram("✅ <b>¡Conexión correcta!</b> Tu plataforma de mercados ya puede enviarte avisos.")
        return

    ahora = datetime.now(timezone.utc)
    ahora_ny, ahora_local = ahora.astimezone(NY), ahora.astimezone(LOCAL)
    hoy_ny = ahora_ny.strftime("%Y-%m-%d")
    minutos_ny = ahora_ny.hour * 60 + ahora_ny.minute
    dia_habil = ahora_ny.weekday() < 5 and hoy_ny not in FERIADOS

    activos = analizar_todo()
    if not activos:
        print("No se pudo descargar ningún dato; se intentará en la próxima ejecución.")
        return

    estado = leer_estado()
    mercado = estado_mercado(ahora_ny)

    # Datos para la página web
    ARCHIVO_DATOS.parent.mkdir(exist_ok=True)
    ARCHIVO_DATOS.write_text(json.dumps({
        "generado": ahora.isoformat(timespec="seconds"),
        "mercado_ny": mercado,
        "activos": activos,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Página actualizada con {len(activos)} activos. Bolsa de Nueva York: {mercado}.")

    # 1) Apertura y cierre de la bolsa de Nueva York
    evento = args.forzar
    # Al pulsar "Run workflow" a mano en GitHub se envía un resumen, para comprobar que todo funciona
    if not evento and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        evento = "resumen"
    if not evento and dia_habil:
        if 9 * 60 + 30 <= minutos_ny < 12 * 60 and estado.get("apertura") != hoy_ny:
            evento = "apertura"
        elif 16 * 60 <= minutos_ny < 19 * 60 and estado.get("cierre") != hoy_ny:
            evento = "cierre"

    titulos = {"apertura": "🔔 ABRIÓ la bolsa de Nueva York",
               "cierre": "🔕 CERRÓ la bolsa de Nueva York · resumen del día",
               "resumen": "📊 Resumen del mercado"}
    if evento:
        enviar_telegram(mensaje_resumen(titulos[evento], activos, ahora_local), args.sin_telegram)
        if evento in ("apertura", "cierre"):
            estado[evento] = hoy_ny

    # 2) Señales nuevas (una vez por activo y por día)
    avisados = estado.get("avisados", {})
    nuevas = []
    for a in activos:
        clave = f"{hoy_ny}:{a['senal']}"
        if a["senal"] != "ESPERAR" and avisados.get(a["id"]) != clave:
            if not evento:  # si ya se mandó el resumen, no repetir
                nuevas.append(a)
            avisados[a["id"]] = clave
    if nuevas and estado.get("iniciado"):
        texto = "\n\n".join([f"⚡ <b>Nueva posibilidad para practicar</b> · {ahora_local:%H:%M}"]
                            + [bloque_senal(a) for a in nuevas]
                            + ([f"📊 {URL_PAGINA}"] if URL_PAGINA else []) + [AVISO_LEGAL])
        enviar_telegram(texto, args.sin_telegram)
    estado["avisados"] = avisados
    estado["iniciado"] = True  # la primera ejecución no envía avalancha de señales
    guardar_estado(estado)


if __name__ == "__main__":
    main()
