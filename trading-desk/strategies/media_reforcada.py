"""Regra da ReinforcedAverageStrategy (Gert Wohlgemuth, freqtrade-strategies, GPL-3.0), reescrita sem mudar nenhum numero.

Compra quando a media curta cruza a media longa para cima e o preco esta acima da media de 100 dias. Vende no cruzamento contrario.
"""
import pandas as pd
TIPO = "posicoes"
FAMILIA = "tendencia_medias"
CAUSA = "Mesma causa da tendencia lenta: altas longas continuam porque compradores chegam aos poucos."
AJUSTES = {"ema_curta": 8, "ema_longa": 21, "sma_48h": 50}  # velas de 4h; fixos do original: lucro 50%, stop 20%
LUCRO, STOP = 0.50, 0.20


def sinais(d):
    """d: velas de 4h. Devolve (entrar, sair) no fechamento de cada vela."""
    c = d.close.ewm(span=AJUSTES["ema_curta"], adjust=False).mean(); l = d.close.ewm(span=AJUSTES["ema_longa"], adjust=False).mean()
    longo = d.close.resample("48h", origin="epoch").last(); n = d.close.resample("48h", origin="epoch").count()
    sma = longo[n == 12].rolling(AJUSTES["sma_48h"]).mean()
    sma.index = sma.index + pd.Timedelta(hours=44)  # so conhecida quando a vela de 48h fecha
    filtro = sma.reindex(d.index, method="ffill")
    sobe = (c > l) & (c.shift(1) <= l.shift(1)); desce = (l > c) & (l.shift(1) <= c.shift(1))
    return sobe & (d.close > filtro) & (d.volume > 0), desce & (d.volume > 0)
