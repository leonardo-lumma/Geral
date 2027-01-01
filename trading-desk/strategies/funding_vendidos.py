"""Vendidos pagando caro para manter a posicao tendem a recomprar."""
FAMILIA = "funding"
CAUSA = "Com funding muito negativo, quem esta vendido paga a cada 8h. Para parar de pagar, precisa recomprar."
AJUSTES = {"funding_max": -0.0005, "hold_h": 24, "stop": 0.08}


def sinais(df):
    return df.funding <= AJUSTES["funding_max"]  # conhecido no inicio da vela; entrada so na vela seguinte
