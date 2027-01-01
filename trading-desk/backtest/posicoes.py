"""Trilha 2, estrategias de varias posicoes: ate 5 moedas, 20% da conta em cada, sem alavancagem.

Mesmos tres criterios de carteira.py. Sinal no fechamento da vela de 4h, execucao na abertura da seguinte.
Se stop e lucro caem na mesma vela, vale o stop.
"""
import numpy as np, pandas as pd
import store
from carteira import fmt, julgar, medir

V = pd.Timedelta(hours=4)


def ler(moedas):
    d = {s: pd.read_pickle(store.RAIZ / f"data/research/{s}_4h.pkl") for s in moedas}
    assert all(x.index.max() < store.CORTE for x in d.values()), "dado oculto vazou"
    return d


def checar_sem_futuro(est, dados):
    rng = np.random.default_rng(1)
    for s, d in dados.items():
        e, x = est.sinais(d)
        for i in list(rng.integers(1500, len(d), 3)) + list(np.flatnonzero(e.to_numpy())[-3:]):
            e2, x2 = est.sinais(d.iloc[: i + 1])
            if e2.iloc[-1] != e.iloc[i] or x2.iloc[-1] != x.iloc[i]: raise SystemExit(f"{est.ID}: usa dado do futuro em {s} {d.index[i]}")


def simular(est, dados, ini, fim, custo=None, vagas=5, fixo=False, atraso=0):
    custo = custo or store.custo_lado
    sig = {s: [x.shift(1 + atraso, fill_value=False) for x in est.sinais(d)] for s, d in dados.items()}
    P = {s: d[["open", "high", "low", "close"]].assign(e=sig[s][0], x=sig[s][1]) for s, d in dados.items()}
    P = {s: {t: r for t, r in zip(p.index, p.itertuples(index=False)) if ini <= t < fim} for s, p in P.items()}
    tempos = pd.date_range(ini, fim, freq="4h", inclusive="left"); ultimo = {s: max(p) for s, p in P.items() if p}
    caixa, pos, curva, ops = 1.0, {}, [], []
    def fechar(s, preco, t, motivo):
        nonlocal caixa
        o = pos.pop(s); v = o["q"] * preco * (1 - custo(s)); caixa += v; ops.append({"s": s, "ent": o["t"], "sai": t, "ret": v / o["pago"] - 1, "pnl": v - o["pago"], "motivo": motivo})
    for t in tempos:
        for s in list(pos):
            b, o = P[s].get(t), pos[s]
            if b is None:
                if t > ultimo[s]: fechar(s, o["ult"], t, "deslistada")
            elif b.x: fechar(s, b.open, t, "sinal")
        pat = caixa + sum(o["q"] * (P[s][t].open if t in P[s] else o["ult"]) for s, o in pos.items())
        for s in P:
            b = P[s].get(t)
            if b is None or not b.e or b.x or s in pos or len(pos) >= vagas: continue
            pago = min((1.0 if fixo else pat) / vagas, caixa)
            if pago < 0.5 / vagas * (1.0 if fixo else pat): continue
            caixa -= pago; pos[s] = {"q": pago / (b.open * (1 + custo(s))), "pago": pago, "ent": b.open, "t": t, "ult": b.open}
        for s in list(pos):
            b, o = P[s].get(t), pos[s]
            if b is None: continue
            stop = o["ent"] * (1 - est.STOP); alvo = o["ent"] * (1 + est.LUCRO) * (1 + custo(s)) / (1 - custo(s)); o["ult"] = b.close
            if b.low <= stop: fechar(s, min(stop, b.open), t, "stop")
            elif b.high >= alvo: fechar(s, max(alvo, b.open), t, "lucro")
        curva.append(caixa + sum(o["q"] * o["ult"] for o in pos.values()))
    c = pd.Series(curva, index=tempos)
    return c.groupby(c.index.floor("D")).last(), pd.DataFrame(ops)


def segurar(moedas, dados, ini, fim):
    f = []
    for s in moedas:
        d = dados[s][(dados[s].index >= ini) & (dados[s].index < fim)]
        f.append((d.close / (d.open.iloc[0] * (1 + store.custo_lado(s)))).groupby(d.index.floor("D")).last())
    return pd.concat(f, axis=1).ffill().mean(axis=1)


def resumo(ops):
    g, l = ops.pnl[ops.pnl > 0].sum(), -ops.pnl[ops.pnl < 0].sum()
    return f"{len(ops)} operacoes, acerto {(ops.pnl > 0).mean():.0%}, PF {g / l:.2f}"


def pesquisa(est):
    d = ler(store.universo()); checar_sem_futuro(est, d); U = lambda x: pd.Timestamp(x, tz="UTC")
    ini, fim = U(store.CFG["historico_inicio"]), store.CORTE
    def bloco(nome, a, b, **k):
        c, ops = simular(est, d, a, b, **k); btc = segurar(["BTCUSDT"], d, a, b); me, mb = medir(c), medir(btc)
        return me, mb, [f"{nome}: {fmt(me)}; {resumo(ops)}", f"    segurar BTC: {fmt(mb)}"], ops
    me, mb, L, ops = bloco("TODA A PESQUISA (fev/2021 a jun/2025)", ini, fim); falhas = julgar(me, mb)
    L.append(f"    info, segurar as 20 moedas: {fmt(medir(segurar(store.universo(), d, ini, fim)))}")
    L += bloco("info, ANTES do periodo publicado (fev/2021 a mai/2023)", ini, U("2023-06-01"))[2]
    L += bloco("info, MESMO periodo publicado (jun/2023 a mai/2025)", U("2023-06-01"), U("2025-05-30"))[2]
    L.append("info, 1 vela de atraso: " + fmt(medir(simular(est, d, ini, fim, atraso=1)[0])))
    top = ops.sort_values("pnl", ascending=False); L.append(f"info, sem as 3 melhores operacoes o lucro somado cai de {ops.pnl.sum():+.0%} para {top.pnl.iloc[3:].sum():+.0%}")
    if me["queda"] > .05: L.append("aviso: passaria da queda de 5% em que a parada de emergencia desliga o robo")
    return falhas, " | ".join(L)


def reproduzir(est):
    """Mesmas 10 moedas, periodo, taxa de 0,1% e US$ 200 fixos do teste publicado. Publicado: +126,5%, 328 operacoes, acerto 33%, PF 1,93, queda 9,7%."""
    moedas = ["ADAUSDT", "AVAXUSDT", "BNBUSDT", "BTCUSDT", "DOGEUSDT", "DOTUSDT", "ETHUSDT", "LINKUSDT", "SOLUSDT", "XRPUSDT"]
    U = lambda x: pd.Timestamp(x, tz="UTC"); d = ler(moedas)
    for rot, a in (("historico desde mai/2023, como no site", "2023-05-01"), ("com aquecimento completo", "2020-10-01")):
        c, ops = simular(est, {s: x[x.index >= U(a)] for s, x in d.items()}, U("2023-06-01"), U("2025-05-30"), custo=lambda s: .001, fixo=True)
        print(f"reproducao ({rot}): {fmt(medir(c))}; {resumo(ops)}")
