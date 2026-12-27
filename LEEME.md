# Mi panel de mercados: guía de instalación

Plataforma **educativa** para practicar en tu cuenta demo de MetaTrader 5:

- **Página web** que se abre en cualquier navegador (celular, PC, tablet) con precios, gráficos, qué va mejor y peor, y posibles operaciones explicadas.
- **Avisos por Telegram** cuando abre y cierra la bolsa de Nueva York (con resumen y análisis) y cuando aparece una nueva posibilidad de compra o venta.
- Funciona **sola en la nube, gratis** (GitHub). No necesitas dejar la PC encendida.

> ⚠️ Solo es para aprender con cuenta demo. No es asesoría financiera.

---

## Paso 1: crear tu bot de Telegram (5 minutos)

1. En Telegram busca **@BotFather** (tiene una insignia azul de verificación) y ábrelo.
2. Escribe `/newbot`, ponle un nombre (por ejemplo «Mis Mercados») y un usuario que termine en `bot` (por ejemplo `mismercados123_bot`).
3. BotFather te dará un **token** parecido a `123456789:AAH...`. **Guárdalo y no se lo pases a nadie.**
4. Abre tu bot nuevo y escríbele «hola».
5. En la PC, abre PowerShell en esta carpeta y ejecuta lo siguiente. Te pedirá el token y te mostrará tu **chat_id** (un número):

```powershell
python obtener_chat_id.py
```

## Paso 2: subir la plataforma a GitHub

1. Crea una cuenta gratis en https://github.com (si no tienes una).
2. Pulsa **New repository**, ponle de nombre `mi-panel-mercados`, márcalo como **Public** y pulsa **Create repository**.
   (Público hace falta para la página gratis. Solo se ven los datos del mercado; tu token queda en secreto.)
3. En el repositorio pulsa **uploading an existing file** y **arrastra todo el contenido de esta carpeta**, incluida la carpeta `.github`. Pulsa **Commit changes**.
   Comprueba que se subió el archivo `.github/workflows/mercados.yml`.

## Paso 3: guardar tus claves de Telegram en secreto

En el repositorio ve a **Settings → Secrets and variables → Actions → New repository secret** y crea dos:

| Nombre | Valor |
|---|---|
| `TELEGRAM_TOKEN` | el token que te dio BotFather |
| `TELEGRAM_CHAT_ID` | el número del paso 1 |

## Paso 4: activar la página web

1. Ve a **Settings → Pages**.
2. En **Branch** elige `main` y la carpeta `/docs`, y pulsa **Save**.
3. En 1 o 2 minutos tu página estará en:
   `https://TU-USUARIO.github.io/mi-panel-mercados/`

## Paso 5: encenderlo

1. Ve a la pestaña **Actions**. Si lo pide, pulsa el botón verde para activar los workflows.
2. Elige **Analizar mercados y avisar** y pulsa **Run workflow**.
3. A partir de ahí se ejecuta solo: cada 30 minutos de lunes a viernes y cada 2 horas el fin de semana (por las cripto).

## En el celular

- Abre la dirección de tu página en el navegador y usa **«Agregar a pantalla de inicio»** para tenerla como una app.
- En la página puedes pulsar **«Activar avisos en este navegador»** para recibir avisos mientras la tienes abierta. Los avisos que llegan siempre, aunque el celular esté bloqueado, son los de Telegram.

---

## Qué avisos te llegarán

| Cuándo | Qué recibes |
|---|---|
| Apertura de Nueva York (9:30 hora de NY) | Qué va mejor y peor, el mejor mercado y las posibilidades de compra o venta con su explicación |
| Cierre de Nueva York (16:00 hora de NY) | Resumen del día con el mismo análisis |
| Durante el día | Aviso cuando aparece una nueva posibilidad (máximo una por activo al día) |

Los avisos pueden llegar entre 5 y 15 minutos tarde, porque GitHub a veces retrasa las tareas programadas.

## Cómo decide las señales

Suma o resta puntos con 4 indicadores. Con +2 o más dice «posible compra», con −2 o menos dice «posible venta» y en otro caso «esperar».

1. **Tendencia:** el precio y las medias móviles de 20 y 50 días.
2. **RSI:** sobrecompra (más de 70) o sobreventa (menos de 30).
3. **MACD:** si el impulso crece o se frena.
4. **Momento:** cuánto subió o bajó en los últimos 5 días.

El **stop loss** se pone a 1,5 veces la volatilidad diaria (ATR) y el **take profit** al doble de distancia (riesgo 1 para ganar 2).

## Personalizar

Edita `config.py` para:

- Cambiar `ZONA_HORARIA` a la de tu país (viene puesta `America/Guayaquil`, hora de Ecuador).
- Poner el saldo de tu demo en `SALDO_DEMO`.
- Agregar o quitar activos de la lista `ACTIVOS`.

Si lo editas en GitHub (pulsando el archivo y luego el lápiz), el cambio se aplica en la siguiente ejecución.

## Probar en tu PC (opcional)

```powershell
python -m pip install -r requirements.txt
```

```powershell
python main.py --sin-telegram --forzar resumen
```

Para probar que Telegram funciona, pon tus claves solo en esta ventana de PowerShell (cambia los valores) y envía un mensaje de prueba:

```powershell
$env:TELEGRAM_TOKEN="tu-token"; $env:TELEGRAM_CHAT_ID="tu-chat-id"; python main.py --prueba
```
