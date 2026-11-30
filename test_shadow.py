"""Pruebas sin red de la lógica de la prueba hacia delante."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shadow import sleeve


def test_fuera_a_vt_y_efectivo():
    idx = pd.date_range("2026-01-01", periods=30, freq="B")
    stocks = pd.DataFrame(100.0, index=idx, columns=["A", "B"])  # sin tendencia: siempre fuera
    sr = stocks.pct_change().fillna(0)
    vt = pd.Series(np.linspace(0.001, 0.002, 30), index=idx)
    assert np.allclose(sleeve(stocks, sr, vt, 5, 10, True), vt)  # fuera = VT
    assert np.allclose(sleeve(stocks, sr, vt, 5, 10, False), 0)  # fuera = efectivo


if __name__ == "__main__":
    test_fuera_a_vt_y_efectivo()
    print("OK: 1 prueba")
