"""Opcoes da Deribit vencem toda sexta as 08:00 UTC. Se o preco caiu na vespera, comprar quando a pressao do vencimento acaba."""
FAMILIA = "vencimento_opcoes"
CAUSA = "Quem vendeu opcoes de venda precisa vender bitcoin para se proteger enquanto o preco cai. No vencimento essa protecao e desmontada por obrigacao, e a pressao de venda some."
MOEDAS = ["BTCUSDT", "ETHUSDT"]  # as que tem mercado grande de opcoes na Deribit
AJUSTES = {"queda": 0.0, "hold_h": 24, "stop": 0.05}


def sinais(df):
    i = df.index
    return (df.close / df.close.shift(24) - 1 < -AJUSTES["queda"]) & (i.dayofweek == 4) & (i.hour == 7)  # vela que fecha na sexta, 08:00 UTC
