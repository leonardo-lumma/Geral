"""Queda em fim de semana com pouco volume e revertida quando o mercado volta."""
FAMILIA = "fim_de_semana"
CAUSA = "No fim de semana ha poucos compradores e a queda sai exagerada; na segunda os grandes voltam."
AJUSTES = {"queda": 0.05, "hold_h": 24, "stop": 0.08}


def sinais(df):
    i = df.index
    ret = df.close / df.close.shift(49) - 1  # domingo 22h contra sexta 21h (UTC)
    return (ret <= -AJUSTES["queda"]) & (i.dayofweek == 6) & (i.hour == 22)
