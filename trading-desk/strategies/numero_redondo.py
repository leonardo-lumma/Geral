"""Stops ficam logo abaixo de numeros redondos; o preco fura, dispara e volta."""
import numpy as np
FAMILIA = "numero_redondo"
CAUSA = "Muita gente poe stop logo abaixo do numero redondo. O furo dispara essas vendas e, sem mais vendedores, o preco volta."
AJUSTES = {"hold_h": 24, "stop": 0.05}  # nivel = 1 algarismo significativo (ex.: 30 mil, 100 mil)


def sinais(df):
    c = df.close
    passo = 10.0 ** np.floor(np.log10(c))
    nivel = np.floor(c / passo) * passo
    minima_24h = df.low.shift(1).rolling(24).min()
    return (df.low < nivel) & (c > nivel) & (minima_24h > nivel)
