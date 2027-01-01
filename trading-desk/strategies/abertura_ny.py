"""Queda na sessao de Londres e compra na abertura de Nova York."""
import numpy as np
FAMILIA = "sessao"
CAUSA = "Uma queda na manha de Londres encontra compradores novos quando Nova York abre."
AJUSTES = {"queda": 0.03, "hold_h": 8, "stop": 0.04}


def sinais(df):
    ny = df.index.tz_convert("America/New_York")
    ret = df.close / df.close.shift(7) - 1  # das 3h as 10h de NY (Londres ja aberta)
    return (ret <= -AJUSTES["queda"]) & (ny.hour == 9) & (ny.dayofweek < 5)
