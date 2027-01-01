"""Tendencia lenta em BTC e ETH. Uma decisao por dia; em dolar quando a tendencia e de baixa."""
TIPO = "carteira"
FAMILIA = "tendencia_lenta"
CAUSA = "Investidores demoram a reagir e depois seguem uns aos outros; fundos de tendencia compram e vendem aos poucos. Por isso altas e quedas longas tendem a durar."
MOEDAS = ["BTCUSDT", "ETHUSDT"]
AJUSTES = {"momento_dias": 84, "vol_dias": 30, "vol_alvo": 0.40}  # 84 dias = 12 semanas, do estudo publicado


def pesos(fech):
    """fech: fechamentos diarios. Devolve a fatia da conta em cada moeda, decidida no fechamento do dia."""
    sobe = fech > fech.shift(AJUSTES["momento_dias"])
    vol = fech.pct_change().rolling(AJUSTES["vol_dias"]).std() * 365 ** 0.5
    tam = (AJUSTES["vol_alvo"] / vol).clip(upper=1) / fech.shape[1]  # no maximo metade da conta em cada; sem alavancagem
    return tam.where(sobe, 0.0).where(fech.shift(AJUSTES["momento_dias"]).notna() & vol.notna())
