"""Compara los cierres de Yahoo (ajustados) con los de Alpaca (ajustados) antes de cambiar DATA_SOURCE.

Se ejecuta en GitHub Actions (necesita las claves de Alpaca). Escribe data/comparar_fuentes.csv.
"""
import pandas as pd
import yfinance as yf

from bot import closes_alpaca
from config import CORE, CRYPTO, UNIVERSE


def main() -> None:
    rows = []
    for t in CORE + UNIVERSE + CRYPTO:
        try:
            y = yf.download(t, period="2y", progress=False, auto_adjust=True)["Close"].squeeze()
            a = closes_alpaca(t)
            j = pd.concat([y.rename("yahoo"), a.rename("alpaca")], axis=1).dropna()
            d = (j["yahoo"] / j["alpaca"] - 1).abs()
            rows.append({"ticker": t, "dias": len(j), "dif_media_pct": round(d.mean() * 100, 3),
                         "dif_max_pct": round(d.max() * 100, 2), "error": ""})
        except Exception as e:  # una fuente caída no debe parar la comparación del resto
            rows.append({"ticker": t, "dias": 0, "dif_media_pct": None, "dif_max_pct": None, "error": str(e)[:120]})
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))
    df.to_csv("data/comparar_fuentes.csv", index=False)


if __name__ == "__main__":
    main()
