"""Preco fecha acima da maior maxima dos ultimos 28 dias: vendidos sao forcados a recomprar e fundos de tendencia entram."""
FAMILIA = "tendencia"
CAUSA = "Acima da maxima de 28 dias ficam os stops de quem esta vendido, que viram compra a mercado; fundos que seguem tendencia compram aos poucos, por regra, nos dias seguintes."
AJUSTES = {"janela_h": 672, "hold_h": 72, "stop": 0.08}


def sinais(df):
    return df.close > df.high.shift(1).rolling(AJUSTES["janela_h"]).max()
