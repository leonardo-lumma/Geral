"""USDT em reais caiu na madrugada, com o dolar da B3 fechado: comprar as 8h e vender ao meio-dia."""
MERCADO = "reais"
FAMILIA = "dolar_fora_do_pregao"
CAUSA = "De noite quase ninguem negocia dolar contra real e o USDT pode cair demais. As 9h o dolar da B3 abre e arbitradores compram o barato ate os precos baterem."
AJUSTES = {"queda": 0.005, "hold_h": 4, "stop": 0.03}


def sinais(df):
    br = df.index.tz_convert("America/Sao_Paulo")
    ult = df.close.where((br.hour == 17) & (br.dayofweek < 5)).ffill()  # preco das 18h do ultimo dia util
    return (df.close / ult - 1 <= -AJUSTES["queda"]) & (br.hour == 7) & (br.dayofweek < 5)  # vela que fecha as 8h
