"""Backtest com o MESMO muro de risco do robo. Sem IA.

  backtest.py <id>          3 periodos dentro dos primeiros 75%
  backtest.py <id> --final  abre os 25% ocultos UMA unica vez (so depois de passar no anterior)
"""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lab"))
from comum import *
import risk_wall as rw
sys.path.insert(0, str(RAIZ / "backtest"))
import carteira, posicoes

ABERTO = RAIZ / "reports/hidden_opened.csv"


def simular(est, dados, ini, fim, atraso=0):
    """Carteira em papel. Sinal na vela fechada, entrada na abertura da vela seguinte (+ atraso)."""
    fila = {}
    for s, df in dados.items():
        for t in df.index[est.sinais(df).fillna(False).to_numpy(bool)]:
            if ini <= t + H and t + H < fim: fila.setdefault(t + (1 + atraso) * H, []).append(s)
    px = {s: (dict(zip(d.index, d[["open", "low", "close"]].to_numpy())), d.index[-1]) for s, d in dados.items()}
    pat = caixa = pico = dia0 = sem0 = store.CFG["saldo_ficticio_usd"]
    pos, trades, curva, recusas = None, [], [], {}
    for t in pd.date_range(ini, fim, freq="h", inclusive="left"):
        stopado = False  # stop no meio da vela: nao da para recomprar na abertura dela
        if t.hour == 0:
            dia0 = pat
            if t.dayofweek == 0: sem0 = pat
        if pos:  # uma familia so = uma posicao por vez
            barra = px[pos["s"]][0].get(t); sai = None
            if barra is not None:
                if t >= pos["fim"]: sai = barra[0]
                elif barra[1] <= pos["stop"]: sai = min(pos["stop"], barra[0]); stopado = True
            elif t > px[pos["s"]][1]: sai = pos["ult"]  # moeda deslistada
            if sai is not None:
                liq = pos["q"] * sai * (1 - pos["c"]); caixa += liq
                trades.append({"t": pos["t"], "s": pos["s"], "pnl": liq - pos["pago"], "ret": liq / pos["pago"] - 1}); pos = None; pat = caixa
        if not pos and not stopado:
            for s in fila.get(t, []):
                b = px[s][0].get(t)
                if b is None: continue
                c = store.custo_lado(s)
                # STOP.flag de 5% nao encerra o backtest: aqui queremos MEDIR a queda total
                conta = rw.Conta(pat, caixa, pat, dia0, sem0, [])
                d = rw.avaliar(conta, est.FAMILIA, b[0], b[0] * (1 - est.STOP), 2 * c)
                if not d.ok: recusas[d.motivo] = recusas.get(d.motivo, 0) + 1; continue
                pago = d.qtd * b[0] * (1 + c); caixa -= pago
                pos = {"s": s, "t": t, "fim": t + est.HOLD * H, "stop": b[0] * (1 - est.STOP), "q": d.qtd, "c": c, "pago": pago, "ult": b[0]}
                if b[1] <= pos["stop"]:  # stop ja na vela da entrada
                    liq = d.qtd * pos["stop"] * (1 - c); caixa += liq
                    trades.append({"t": t, "s": s, "pnl": liq - pago, "ret": liq / pago - 1}); pos = None; pat = caixa
                break
        if pos:
            b = px[pos["s"]][0].get(t)
            if b is not None: pos["ult"] = b[2]
            pat = caixa + pos["q"] * pos["ult"] * (1 - pos["c"])
        pico = max(pico, pat); curva.append(pat / pico - 1)
    if pos:
        liq = pos["q"] * pos["ult"] * (1 - pos["c"]); pat = caixa + liq
        trades.append({"t": pos["t"], "s": pos["s"], "pnl": liq - pos["pago"], "ret": liq / pos["pago"] - 1})
    return trades, pat, -min(curva), recusas


def medir(trades, final, queda):
    p = np.array([x["pnl"] for x in trades]); g, l = p[p > 0].sum(), -p[p < 0].sum()
    return {"n": len(p), "lucro": final / store.CFG["saldo_ficticio_usd"] - 1, "pf": g / l if l else float("inf"), "queda": queda,
            "acerto": (p > 0).mean() if len(p) else 0, "sem3": np.sort(p)[:-3].sum() / store.CFG["saldo_ficticio_usd"] if len(p) > 3 else -1}


fmt = lambda m: f"n={m['n']} lucro={m['lucro']:+.2%} PF={m['pf']:.2f} queda={m['queda']:.1%} acerto={m['acerto']:.0%}" + (" (ao vivo o STOP.flag de 5% teria parado)" if m['queda'] > .05 else "")


def pesquisa(est):
    if getattr(est, "TIPO", "") == "carteira":  # trilha 2
        exigir_etapa(est, "nota"); return carteira.pesquisa(est)
    if getattr(est, "TIPO", "") == "posicoes": exigir_etapa(est, "nota"); return posicoes.pesquisa(est)
    exigir_etapa(est, "gemeos")
    dados, _ = dados_de(est); ini = pd.Timestamp(store.CFG["historico_inicio"], tz="UTC")
    cortes = pd.date_range(ini, store.CORTE, periods=4).floor("h")
    partes = [medir(*simular(est, dados, a, b)[:3]) for a, b in zip(cortes, cortes[1:])]
    tot = medir(*simular(est, dados, ini, store.CORTE)[:3])
    falhas = []
    if sum(p["lucro"] > 0 for p in partes) < 2: falhas.append("menos de 2 periodos positivos")
    if tot["lucro"] <= 0: falhas.append("resultado geral negativo")
    if tot["pf"] < 1.2: falhas.append("PF abaixo de 1,2")
    if tot["queda"] > 0.08: falhas.append("queda acima de 8%")
    txt = " | ".join(f"P{i+1}: {fmt(p)}" for i, p in enumerate(partes)) + f" | TOTAL: {fmt(tot)}"
    return falhas, txt


def final(est):
    exigir_etapa(est, "backtest_pesquisa")
    if ABERTO.exists() and any(r["id"] == est.ID for r in csv.DictReader(ABERTO.open())): raise SystemExit("Recusado: os dados ocultos ja foram abertos uma vez para esta ideia.")
    novo = not ABERTO.exists()
    with ABERTO.open("a") as f: f.write(("utc,id,hash\n" if novo else "") + f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M},{est.ID},{est.HASH}\n")
    dados = store.completo_exame_final("EXAME-FINAL"); fim = max(d.index[-1] for d in dados.values()) + H
    if getattr(est, "TIPO", "") == "carteira": return carteira.final(est, dados)
    dados = {s: dados[s] for s in getattr(est, "MOEDAS", dados)}
    ini = pd.Timestamp(store.CFG["historico_inicio"], tz="UTC")
    o = medir(*simular(est, dados, store.CORTE, fim)[:3]); a = medir(*simular(est, dados, store.CORTE, fim, atraso=1)[:3])
    n_pesq = len(simular(est, dados, ini, store.CORTE)[0]); falhas = []
    if o["lucro"] <= 0: falhas.append("periodo oculto negativo")
    if o["pf"] < 1.2: falhas.append("PF oculto abaixo de 1,2")
    if o["queda"] > 0.08: falhas.append("queda oculta acima de 8%")
    if o["n"] < 30: falhas.append("menos de 30 operacoes ocultas")
    if o["n"] + n_pesq < 120: falhas.append("menos de 120 operacoes no total")
    if a["lucro"] <= 0: falhas.append("negativo com 1 vela de atraso")
    if o["sem3"] <= 0: falhas.append("negativo sem as 3 melhores operacoes")
    return falhas, f"OCULTO: {fmt(o)} | 1 vela atrasada: {a['lucro']:+.2%} | sem as 3 melhores: {o['sem3']:+.2%} | total de operacoes: {o['n'] + n_pesq}"


if __name__ == "__main__":
    est = carregar(sys.argv[1]); exigir_regra_travada(est)
    if getattr(est, "TIPO", "") == "posicoes" and "--final" in sys.argv: raise SystemExit("Recusado: exame final ainda nao escrito para este tipo.")
    if getattr(est, "MERCADO", ""): raise SystemExit("Recusado: o backtest ainda nao sabe simular o mercado em reais.")
    fin = "--final" in sys.argv
    etapa = "backtest_final" if fin else "backtest_pesquisa"
    falhas, txt = (final if fin else pesquisa)(est)
    registrar(est, etapa, not falhas, txt)
    if falhas: enterrar(est, etapa, "; ".join(falhas) + ". " + txt)
    elif fin:
        w = RAIZ / "reports/winners.csv"; novo = not w.exists()
        with w.open("a") as f: f.write(("id,hash,aprovado,evidencia\n" if novo else "") + f"{est.ID},{est.HASH},nao,\"{txt}\"\n")
    print("FALHOU: " + "; ".join(falhas) if falhas else "PASSOU", "\n", txt.replace(" | ", "\n  "))
