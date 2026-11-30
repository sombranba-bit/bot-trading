"""Backtest de la cartera del bot frente a VWCE, en el mismo periodo:

- Acciones con tendencia (42, a partes iguales, 25 %): entran o salen según la media de 20/100 días.
- VT y bitcoin comprados y mantenidos (60 % y 15 %), con reequilibrio diario (aproximación).
- Cartera del bot: 60 % VT + 25 % acciones con tendencia + 15 % bitcoin.
- VWCE comprar y mantener: referencia global.

Limitación: solo cubre la señal de tendencia. El criterio de infravaloración necesita históricos de
P/E y precios objetivo que Yahoo no ofrece de forma fiable, así que no se puede backtestear.
Sesgo: el cesto son las acciones de hoy, lo que favorece a los escenarios que las mantienen.

Uso: python backtest.py (necesita acceso a Yahoo: se ejecuta en GitHub Actions).
"""
import os

import pandas as pd
import yfinance as yf

from config import ASSETS, BENCHMARK, CORE, CRYPTO, STOCK_BUDGET, UNIVERSE
from strategy import signal

START = "2018-01-01"
FEE = 0.001  # 0,1 % por cambio de posición, para no ser optimistas


def metrics(r):
    """Rentabilidad total, anual y caída máxima de una serie de retornos diarios."""
    eq = (1 + r).cumprod()
    return {"total": eq.iloc[-1] - 1, "anual": eq.iloc[-1] ** (252 / len(r)) - 1,
            "max_caida": (eq / eq.cummax() - 1).min()}


def main() -> None:
    close = yf.download(CORE + UNIVERSE + CRYPTO + [BENCHMARK], start=START, progress=False, auto_adjust=True)["Close"]
    bench = close.pop(BENCHMARK).dropna()
    close = close.loc[bench.index[0]:].reindex(bench.index).ffill().dropna(axis=1, how="all")  # días de bolsa (bitcoin se alinea)

    ret = close.pct_change().fillna(0)
    stocks = close[UNIVERSE]
    sr = stocks.pct_change().fillna(0)
    pos = stocks.apply(signal)
    trades = pos.diff().abs().fillna(0)
    sleeve = (pos * sr - trades * FEE).mean(axis=1)  # 42 acciones a partes iguales; fuera = efectivo (0)
    vt, btc = ret["VT"], ret["BTC-USD"]
    total = sum(ASSETS.values()) + STOCK_BUDGET
    w = {t: a / total for t, a in ASSETS.items()}
    sl = STOCK_BUDGET / (sum(ASSETS.values()) + STOCK_BUDGET)
    bot = w["VT"] * vt + w["BTC-USD"] * btc + sl * sleeve
    # Variante 1: al salir de tendencia, VT en vez de efectivo
    sleeve_vt = ((pos * sr).add((1 - pos).mul(vt, axis=0), fill_value=0) - trades * FEE).mean(axis=1)
    # Variante 2: tendencia más lenta (50/200)
    pos50 = stocks.apply(lambda c: (c.rolling(50).mean() > c.rolling(200).mean()).shift(1).fillna(False).astype(float))
    sleeve50 = (pos50 * sr - pos50.diff().abs().fillna(0) * FEE).mean(axis=1)
    scenarios = {
        "VT comprar y mantener": vt,
        "Acciones con tendencia (42)": sleeve,
        "Cartera del bot (60/25/15)": bot,
        "VWCE comprar y mantener": bench.pct_change().fillna(0).reindex(close.index).fillna(0),
        # Variantes para aislar efectos (no cambian la cartera del bot)
        "Acciones comprar y mantener (42, a partes iguales)": sr.mean(axis=1),
        "VT 85 / bitcoin 15 (sin acciones)": 0.85 * vt + 0.15 * btc,
        "VT 60 / acciones con tendencia 40 (sin bitcoin)": 0.6 * vt + 0.4 * sleeve,
        "VT 60 / acciones comprar y mantener 25 / bitcoin 15": 0.6 * vt + 0.25 * sr.mean(axis=1) + 0.15 * btc,
        "Bot con VT al salir de tendencia": w["VT"] * vt + w["BTC-USD"] * btc + sl * sleeve_vt,
        "Bot con tendencia 50/200": w["VT"] * vt + w["BTC-USD"] * btc + sl * sleeve50,
        "Bot con bitcoin 5 % (VT 70 / acciones 25 / BTC 5)": 0.70 * vt + 0.25 * sleeve + 0.05 * btc,
    }

    rows = []
    trades_by = {"Acciones con tendencia (42)": trades}
    for name, r in scenarios.items():
        n_ops = int(trades_by[name].sum().sum()) if name in trades_by else 0
        rows.append({"escenario": name, **metrics(r), "operaciones": n_ops})
    df = pd.DataFrame(rows)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/backtest.csv", index=False)  # el flujo lo guarda en el repositorio

    show = df.copy()
    for col in ("total", "anual", "max_caida"):
        show[col] = show[col].map("{:.1%}".format)
    print(f"Periodo: {close.index[0].date()} a {close.index[-1].date()} · {close.shape[1]} activos")
    print(show.to_string(index=False))


if __name__ == "__main__":
    main()
