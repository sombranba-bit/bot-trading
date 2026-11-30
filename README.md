# bot-trading

Bot de trading en **simulación (paper trading)**, con informe diario y pronósticos. No opera con dinero real. No es asesoramiento financiero.

## Cómo funciona

- **Cartera** (`config.py`, `ASSETS`): VT (ETF mundial) 60.000 USD, comprar y mantener; 42 acciones de EE. UU. con 25.000 USD en total, con regla de tendencia (media de 20 días sobre la de 100); bitcoin 15.000 USD, comprar y mantener.
- **Reposición de pesos:** si VT o bitcoin bajan del 90 % de su objetivo, el bot compra la diferencia, sin superar el tope `MAX_INVESTED`.
- **Filtro de caída:** existe en `strategy.py`, pero está desactivado (`DROP = 1.0`).
- **Bot** (`bot.yml`): está programado cada 30 minutos, pero GitHub suele retrasar o saltar las ejecuciones programadas (en la práctica, unas pocas al día). Ajusta las posiciones en Alpaca paper. Un aviso de Telegram por ejecución con los movimientos.
- **Informe diario** (`daily.yml`): lunes a viernes, tras el cierre de EE. UU. Compara la simulación con VWCE, publica la página y envía el informe a Telegram.
- **Pronósticos** (informativos, no operan): se registra cada cambio de señal de tendencia en `data/senales.csv` y se evalúa a 90 días frente a VWCE.
- **Precios:** por defecto de Yahoo Finance. `DATA_SOURCE = "alpaca"` usa la API oficial de Alpaca, apagado por ahora. La comparación (`comparar_fuentes.yml`, `data/comparar_fuentes.csv`) da una diferencia media de 0,03 % entre ambos, pero hasta 2,4 % en algunos días, probablemente porque el feed gratuito IEX de Alpaca no recoge todas las operaciones. Por eso no se cambia.

## Ficheros

- `config.py`: universo, pesos, topes, costes y fuente de precios.
- `bot.py`: órdenes en Alpaca paper y avisos.
- `strategy.py`, `signals.py`: reglas de tendencia y señales.
- `forecast.py`: registro de cambios de señal.
- `screen.py`: screening de infravaloración (Yahoo Finance, no oficial). Avisa si Yahoo no devuelve datos para más de la mitad de las acciones.
- `report.py`, `page.py`: informe diario y diseño de la página.
- `backtest.py`: compara la cartera con VWCE y varias variantes (`data/backtest.csv`). Mejor variante probada: tendencia 50/200 (207 % total, caída máxima −30 %, frente a 183 % y −32 % de la cartera actual). Está elegida entre varias pruebas sobre los mismos datos, así que hay riesgo de sobreajuste; no se ha aplicado.
- `test_sources.py`: pruebas sin red. Se ejecutan con `python test_sources.py`.

## Secretos (Settings → Secrets and variables → Actions)

- `ALPACA_API_KEY`, `ALPACA_API_SECRET`: claves de paper trading.
- `TELEGRAM_TOKEN`, `TELEGRAM_CHAT_ID`: opcionales, para los avisos.

## Parar el bot

Crear un fichero llamado `KILL_SWITCH` en la raíz del repositorio.

## Limitaciones

- Los datos de Yahoo Finance no son oficiales y pueden faltar o cambiar sin aviso.
- Los precios objetivo de analistas suelen ser optimistas.
- El backtest de 2018 a 2026 ya se ha visto, así que cualquier ajuste basado en él está contaminado. Lo que cuenta es el rendimiento en paper trading desde el inicio.
- Parte del resultado del backtest viene del bitcoin.
- Los impuestos (ganancias patrimoniales) no están modelados.
