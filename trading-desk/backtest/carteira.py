"""Trilha 2: estrategias de carteira (poucas decisoes, posicao por semanas).

Criterios combinados com o dono ANTES de qualquer resultado, iguais na pesquisa e no periodo oculto:
  1. lucro depois dos custos
  2. rende mais por risco (Sharpe) do que segurar bitcoin
  3. queda maxima de no maximo METADE da queda de segurar bitcoin
O resto do relatorio e informativo. Chamado por backtest.py, que e a unica porta dos dados ocultos.
"""
import numpy as np, pandas as pd
import store

FAIXA = 0.05  # so mexe se a fatia desejada mudou mais de 5 pontos da conta (ou se e para zerar)


def diario_pesquisa(est):
    d = {s: pd.read_pickle(store.RAIZ / f"data/research/{s}_1d.pkl") for s in est.MOEDAS}
    assert all(x.index.max() < store.CORTE for x in d.values()), "dado oculto vazou"
    return juntar(d)


def juntar(d):
    return pd.DataFrame({s: x.open for s, x in d.items()}).dropna(), pd.DataFrame({s: x.close for s, x in d.items()}).dropna()


def checar_sem_futuro(est, fech):
    cheio = est.pesos(fech)
    for i in np.random.default_rng(1).integers(200, len(fech), 40):
        if not np.allclose(est.pesos(fech.iloc[: i + 1]).iloc[-1], cheio.iloc[i], equal_nan=True):
            raise SystemExit(f"{est.ID}: usa dado do futuro em {fech.index[i].date()}")


def simular(alvo, ab, fe, ini, fim, atraso=0, mult=None):
    """alvo decidido no fechamento de um dia, executado na ABERTURA do dia seguinte (+ atraso)."""
    alvo = alvo.shift(1 + atraso); dias = fe.index[(fe.index >= ini) & (fe.index < fim)]
    custo = np.array([store.custo_lado(s, mult) for s in fe.columns])
    caixa, q, curva, n, pago, expo = 1.0, np.zeros(fe.shape[1]), [], 0, 0.0, []
    for d in dias:
        o, w = ab.loc[d].to_numpy(), alvo.loc[d].fillna(0).to_numpy(float)
        pat = caixa + (q * o).sum(); atual = q * o / pat
        muda = (np.abs(w - atual) > FAIXA) | ((w == 0) & (q > 0))
        for passo in (-1, 1):  # vende antes de comprar
            for k in np.flatnonzero(muda):
                v = (w[k] - atual[k]) * pat
                if np.sign(v) != passo: continue
                if v > 0: v = min(v, caixa / (1 + custo[k]))
                q[k] = 0.0 if w[k] == 0 else q[k] + v / o[k]
                caixa -= v + abs(v) * custo[k]; pago += abs(v) * custo[k] / pat; n += 1
        tot = caixa + (q * fe.loc[d].to_numpy()).sum(); curva.append(tot); expo.append(1 - caixa / tot)
    return pd.Series(curva, index=dias), n, pago, float(np.mean(expo))


def segurar(moedas, ab, fe, ini, fim):
    """Compra no primeiro dia, paga o custo uma vez e nao mexe mais."""
    dias = fe.index[(fe.index >= ini) & (fe.index < fim)]
    return sum(fe.loc[dias, s] / (ab.loc[dias[0], s] * (1 + store.custo_lado(s))) for s in moedas) / len(moedas)


def medir(c):
    r = np.diff(np.log(np.r_[1.0, c.to_numpy()])); s = np.exp(r) - 1
    pico = np.maximum.accumulate(np.r_[1.0, c.to_numpy()])[1:]
    return {"lucro": c.iloc[-1] - 1, "aa": c.iloc[-1] ** (365 / len(c)) - 1, "sharpe": s.mean() / s.std() * 365 ** .5 if s.std() else 0.0, "queda": float((1 - c / pico).max())}


fmt = lambda m: f"lucro {m['lucro']:+.1%} ({m['aa']:+.1%} a.a.), Sharpe {m['sharpe']:.2f}, queda maxima {m['queda']:.1%}"


def julgar(e, b):
    f = []
    if e["lucro"] <= 0: f.append("sem lucro depois dos custos")
    if e["sharpe"] <= b["sharpe"]: f.append("nao rende mais por risco que segurar bitcoin")
    if e["queda"] > b["queda"] / 2: f.append("queda maior que metade da do bitcoin")
    return f


def relatorio(est, ab, fe, ini, fim):
    alvo = est.pesos(fe); c, n, pago, expo = simular(alvo, ab, fe, ini, fim)
    b = segurar(["BTCUSDT"], ab, fe, ini, fim); me, mb = medir(c), medir(b)
    L = [f"Periodo {c.index[0].date()} a {c.index[-1].date()}", f"ESTRATEGIA: {fmt(me)}; {n} ordens, custo somado {pago:.1%}, exposicao media {expo:.0%}", f"SEGURAR BTC: {fmt(mb)}",
         f"info, segurar BTC+ETH meio a meio: {fmt(medir(segurar(est.MOEDAS, ab, fe, ini, fim)))}", f"info, 1 dia de atraso: {fmt(medir(simular(alvo, ab, fe, ini, fim, atraso=1)[0]))}"]
    med = alvo[(alvo.index >= ini) & (alvo.index < fim)].mean(); fixo = alvo * 0 + med  # mesma exposicao media, sem nenhuma regra
    L.append(f"info, mesma exposicao media sem regra: {fmt(medir(simular(fixo.ffill().bfill(), ab, fe, ini, fim)[0]))}")
    if me["queda"] > .05: L.append("aviso: passaria da queda de 5% que cria o STOP.flag no muro de risco atual")
    return julgar(me, mb), L, c, b


def pesquisa(est):
    ab, fe = diario_pesquisa(est); checar_sem_futuro(est, fe)
    ini = est.pesos(fe).dropna().index[0] + pd.Timedelta(days=1)  # primeiro dia em que a regra existe
    falhas, L, c, b = relatorio(est, ab, fe, ini, store.CORTE)
    for ano in sorted(set(c.index.year)):
        m = c.index.year == ano; i = np.flatnonzero(m)[0]; base = lambda x: x.iloc[i - 1] if i else 1.0
        L.append(f"info, {ano}: estrategia {c[m].iloc[-1] / base(c) - 1:+.0%}, BTC {b[m].iloc[-1] / base(b) - 1:+.0%}")
    return falhas, " | ".join(L)


def final(est, horario):
    """Recebe de backtest.py as velas de 1h ja abertas; junta com o diario de pesquisa para aquecer a regra."""
    d = {}
    for s in est.MOEDAS:
        x = horario[s][horario[s].index >= store.CORTE]
        d[s] = pd.concat([pd.read_pickle(store.RAIZ / f"data/research/{s}_1d.pkl")[["open", "close"]], x.resample("1D").agg({"open": "first", "close": "last"}).dropna()])
    ab, fe = juntar(d)
    falhas, L, _, _ = relatorio(est, ab, fe, store.CORTE, fe.index[-1] + pd.Timedelta(days=1))
    return falhas, " | ".join(L)
