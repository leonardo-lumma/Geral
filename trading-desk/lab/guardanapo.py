"""Prova do guardanapo: 20 eventos mais recentes contra 20 momentos comuns. Uso: guardanapo.py <id>"""
import sys
from comum import *

def rodar(id_):
    est = carregar(id_); exigir_regra_travada(est)
    exigir_etapa(est, "nota")
    dados, _ = dados_de(est); checar_sem_futuro(est, dados)
    todos = eventos(est, dados)
    # moedas caem juntas: eventos dentro da mesma janela contam como UM so
    ult, livre = [], None
    for t, s in reversed(todos):
        if (livre is None or t + est.HOLD * H <= livre) and operar(dados[s], t + H, est.HOLD, None, 0) is not None:
            ult.append((t, s)); livre = t
        if len(ult) == 20: break
    if len(ult) < 20:
        m = f"so {len(ult)} eventos independentes; precisa de 20"
        registrar(est, "guardanapo", False, m); enterrar(est, "guardanapo", m); print("FALHOU:", m); return False
    rng, comuns = np.random.default_rng(7), []
    for t, s in ult:
        reais = [x for x, y in todos if y == s]
        cand = [t + pd.Timedelta(days=7 * k) for k in range(-12, 13) if k]  # mesma hora e dia da semana
        cand = [c for c in cand if all(abs(c - r) > est.HOLD * H for r in reais)]
        rng.shuffle(cand)
        for c in cand:
            r = operar(dados[s], c + H, est.HOLD, None, store.custo_lado(s, 1))
            if r is not None: comuns.append(r); break
    bruto = [operar(dados[s], t + H, est.HOLD, None, 0) for t, s in ult]
    liq = [operar(dados[s], t + H, est.HOLD, None, store.custo_lado(s, 1)) for t, s in ult]
    acertos, med, medc = sum(b > 0 for b in bruto), np.median(liq), np.median(comuns)
    ok = acertos >= 12 and med > 0 and med > medc
    m = f"{acertos}/20 subiram; mediana liquida {med:+.2%} contra {medc:+.2%} em {len(comuns)} momentos comuns; {len(todos)} eventos no total"
    registrar(est, "guardanapo", ok, m)
    if ok:
        with (RAIZ / "ideas/survivors.md").open("a") as f: f.write(f"- **{id_}** ({est.FAMILIA}): {m}\n")
    else: enterrar(est, "guardanapo", m)
    with (RAIZ / "reports/napkin.md").open("a") as f: f.write(f"| {id_} | {'passou' if ok else 'falhou'} | {m} |\n")
    print("PASSOU:" if ok else "FALHOU:", id_, m); return ok

if __name__ == "__main__":
    for i in sys.argv[1:]: rodar(i)
