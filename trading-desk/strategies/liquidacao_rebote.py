"""Vendas forcadas derrubam o preco rapido demais; quem foi liquidado nao escolheu vender."""
FAMILIA = "liquidacao"
CAUSA = "Corretoras vendem posicoes alavancadas a mercado, sem olhar preco. Acabada a venda forcada, o preco tende a voltar."
AJUSTES = {"queda_1h": 0.04, "hold_h": 24, "stop": 0.08}  # volume 3x a media de 7 dias e regra fixa da pagina 3


def sinais(df):
    ret = df.close / df.close.shift(1) - 1
    vol = df.volume / df.volume.rolling(168).mean().shift(1)
    return (ret <= -AJUSTES["queda_1h"]) & (vol >= 3)
