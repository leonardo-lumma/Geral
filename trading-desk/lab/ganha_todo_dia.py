"""Demonstracao (nao e candidata): robo que so vende no lucro. BTC, dados de pesquisa. Mostra o que a taxa de acerto esconde."""
from comum import *
df = store.pesquisa()["BTCUSDT"]; c = store.custo_lado("BTCUSDT", 1); o, h, cl = (df[x].to_numpy() for x in ("open", "high", "close"))
for alvo in (0.003, 0.01):
    i, n, dias, caixa, curva, maior, dv = 0, 0, set(), 1.0, [], 0, df.index.floor("D")
    while i < len(df):
        ent = o[i]; meta = ent * (1 + c) / (1 - c) * (1 + alvo); q = caixa / (ent * (1 + c))
        hit = np.flatnonzero(h[i:] >= meta); j = i + hit[0] if len(hit) else len(df) - 1
        curva.append(q * cl[i:j + 1] * (1 - c)); maior = max(maior, j - i)
        if not len(hit): break
        caixa = q * meta * (1 - c); n += 1; dias.add(dv[j]); i = j + 1
    x = np.concatenate(curva); pico = np.maximum.accumulate(x); tot = len(set(dv))
    print(f"alvo {alvo:.1%}: {n} vendas, 100% no lucro; lucro em {len(dias)} de {tot} dias ({len(dias)/tot:.0%}); maior espera preso {maior/24:.0f} dias; pior queda {1-(x/pico).min():.0%}; final {x[-1]-1:+.0%} x segurar {cl[-1]/o[0]-1:+.0%}")
