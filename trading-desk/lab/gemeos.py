"""Laboratorio: evento real contra gemeos falsos (antes e 24h depois) e contra comprar BTC. Uso: gemeos.py <id>"""
import sys
from comum import *

def rodar(id_):
    est = carregar(id_); exigir_regra_travada(est)
    exigir_etapa(est, "guardanapo")
    dados, (ref, dref) = dados_de(est); checar_sem_futuro(est, dados)
    evs = eventos(est, dados); hs = est.HOLD * H
    brutos = {s: dados[s].index[est.sinais(dados[s]).fillna(False).to_numpy(bool)] for s in dados}
    op = lambda s, t, a=None: operar(dref if a else dados[s], t + H, est.HOLD, est.STOP, store.custo_lado(a or s))
    real = [(t, s, op(s, t)) for t, s in evs]
    real = [x for x in real if x[2] is not None]
    def par(nome, desl, a=None):
        """Mesmos eventos dos dois lados: media real e media do falso."""
        R, F = [], []
        for t, s, v in real:
            f = t + desl
            if desl and sobrepoe(brutos[s], f, t, hs): continue  # data falsa em cima de evento real
            x = op(s, f, a)
            if x is not None: R.append(v); F.append(x)
        return nome, np.mean(R) if R else np.nan, np.mean(F) if F else np.nan, len(R)
    # o gemeo anterior precisa TERMINAR antes da queda que dispara o sinal, senao carrega a queda e perde de proposito
    pares = [par("gemeo antes", -(hs + 48 * H)), par("gemeo 24h depois", 24 * H), par("comprar BTC", 0 * H, ref)]
    v = pd.Series([x[2] for x in real], index=[x[0].floor("D") for x in real])
    dias = v.groupby(level=0).mean()  # 15 moedas caindo no mesmo dia = 1 evento
    t_stat = dias.mean() / dias.std() * len(dias) ** .5
    ok = bool(v.mean() > 0 and dias.mean() > 0 and t_stat >= t_minimo() and all(n >= 20 and r > x for _, r, x, n in pares))
    txt = f"real {v.mean():+.2%} por operacao (n={len(v)}), {dias.mean():+.2%} por dia independente (n={len(dias)}, t={t_stat:.1f}, minimo {t_minimo():.1f}); " + "; ".join(f"{k}: real {r:+.2%} x falso {x:+.2%} (n={n})" for k, r, x, n in pares)
    registrar(est, "gemeos", ok, txt)
    if not ok: enterrar(est, "gemeos", "ja com custos: " + txt)
    print("PASSOU:" if ok else "FALHOU:", id_, txt)
    for nome, x in (("exemplo de operacao", real[0]),): print(f"  {nome}: {x[1]} sinal {x[0]:%Y-%m-%d %Hh} UTC -> {x[2]:+.2%}")
    return ok

if __name__ == "__main__":
    for i in sys.argv[1:]: rodar(i)
