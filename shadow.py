"""Prueba hacia delante: no opera. Mide desde START lo que habrían rendido tres modelos de la cartera:
la actual (tendencia 20/100), tendencia 50/200 y salida a VT (en vez de efectivo). Escribe data/shadow.csv.
"""
import os

import pandas as pd
import yfinance as yf

from config import ASSETS, CORE, CRYPTO, STOCK_BUDGET, UNIVERSE

START = "2026-11-30"  # primer día de medición; antes no cuenta
FEE = 0.001


def trend(stocks, fast, slow):
    """1 = dentro (media corta sobre la larga), con la señal del día anterior."""
    return stocks.apply(lambda c: (c.rolling(fast).mean() > c.rolling(slow).mean()).shift(1).fillna(False).astype(float))


def sleeve(stocks, sr, vt, fast, slow, fuera_a_vt):
    """Rentabilidad diaria del bloque de acciones, a partes iguales, con coste por cambio."""
    pos = trend(stocks, fast, slow)
    fuera = (1 - pos).mul(vt, axis=0) if fuera_a_vt else 0
    return (pos * sr + fuera - pos.diff().abs().fillna(0) * FEE).mean(axis=1)


def main() -> None:
    close = yf.download(CORE + UNIVERSE + CRYPTO, period="3y", progress=False, auto_adjust=True)["Close"]
    close = close.reindex(close["VT"].dropna().index).ffill()  # días de bolsa; bitcoin se alinea
    ret = close.pct_change().fillna(0)
    stocks, sr, vt, btc = close[UNIVERSE], ret[UNIVERSE], ret["VT"], ret["BTC-USD"]
    total = sum(ASSETS.values()) + STOCK_BUDGET
    w_vt, w_btc, w_acc = ASSETS["VT"] / total, ASSETS["BTC-USD"] / total, STOCK_BUDGET / total
    modelos = pd.DataFrame({
        "actual_20_100": w_vt * vt + w_btc * btc + w_acc * sleeve(stocks, sr, vt, 20, 100, False),
        "tendencia_50_200": w_vt * vt + w_btc * btc + w_acc * sleeve(stocks, sr, vt, 50, 200, False),
        "salida_a_VT_20_100": w_vt * vt + w_btc * btc + w_acc * sleeve(stocks, sr, vt, 20, 100, True),
    })
    medido = modelos.loc[START:].iloc[1:]  # base = cierre de START
    eq = ((1 + medido).cumprod() - 1) * 100
    eq.index = eq.index.date
    eq.index.name = "fecha"
    os.makedirs("data", exist_ok=True)
    eq.round(3).to_csv("data/shadow.csv")
    print(eq.tail(5).to_string() if len(eq) else "Sin días medidos todavía desde " + START)


if __name__ == "__main__":
    main()
