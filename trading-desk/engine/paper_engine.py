"""Robo em papel (dinheiro ficticio). Python puro, sem IA.

  paper_engine.py --once   uma volta (para agendador)
  paper_engine.py --loop   fica ligado, uma volta por minuto

So opera estrategias com aprovado=sim em reports/winners.csv e com as regras intactas (hash).
Todo sinal deixa registro: ou em paper_trades.csv ou em skipped.csv.
"""
import csv, json, os, sys, time
from pathlib import Path
import pandas as pd
RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "lab"), str(RAIZ / "engine")]
from comum import H, carregar, operar, store  # noqa: E402
import risk_wall as rw  # noqa: E402

VALIDADE = pd.Timedelta(minutes=10)   # sinal vale ate 10 min depois do fechamento da vela
PRECO_VELHO = pd.Timedelta(seconds=60)
T = lambda x: pd.Timestamp(x)


class Robo:
    def __init__(self, feed, pasta=None, estrategias=None):
        self.f, self.p = feed, Path(pasta or RAIZ / "reports")
        self.flag = (self.p if pasta else RAIZ) / "STOP.flag"
        self.arq = self.p / "estado.json"
        self.est = estrategias if estrategias is not None else self._aprovadas()
        s0 = store.CFG["saldo_ficticio_usd"]
        self.e = json.loads(self.arq.read_text()) if self.arq.exists() else {
            "inicio": str(feed.agora()), "caixa": s0, "pico": s0, "patrimonio": s0, "dia": "", "ini_dia": s0, "semana": "", "ini_semana": s0,
            "abertas": [], "fechadas": [], "puladas": [], "vistos": {}, "spreads": {}, "pausadas": {}}

    def _aprovadas(self):
        w, out = self.p / "winners.csv", []
        if w.exists():
            for r in csv.DictReader(w.open()):
                if r["aprovado"].strip().lower() == "sim":
                    m = carregar(r["id"])
                    if m.HASH != r["hash"]: raise SystemExit(f"{m.ID}: regras mudaram depois da aprovacao. Recusado.")
                    out.append(m)
        return out

    def salvar(self):
        """O estado e a fonte da verdade (gravacao atomica); os CSVs sao copias dele."""
        tmp = self.arq.with_suffix(".tmp")
        with tmp.open("w") as f: json.dump(self.e, f, indent=1); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, self.arq)
        for nome, linhas in (("paper_trades.csv", self.e["fechadas"]), ("skipped.csv", self.e["puladas"])):
            if linhas:
                with (self.p / nome).open("w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)

    def log_risco(self, agora, oid, motivo):
        with (self.p / "risk.log").open("a") as f: f.write(f"{agora:%Y-%m-%d %H:%M:%S} {oid} {motivo}\n")

    def volta(self):
        agora, self.cache = self.f.agora(), {}
        self.sair(agora); self.marcar(agora); self.amostrar(agora); self.imaginarias(agora); self.entrar(agora); self.revisar(); self.salvar()

    def velas(self, s, funding=False):
        if (s, funding) not in self.cache: self.cache[s, funding] = self.f.velas(s, funding)
        return self.cache[s, funding]

    def sair(self, agora):
        """Saidas de protecao rodam SEMPRE, com ou sem STOP.flag."""
        for o in list(self.e["abertas"]):
            ent, fim, preco, motivo = T(o["entrada_utc"]), T(o["fim"]), None, None
            v = self.velas(o["moeda"]); v = v[(v.index >= ent.ceil("h")) & (v.index < min(fim, agora.floor("h")))]
            furo = v[v.low <= o["stop"]]
            if len(furo): preco, motivo = min(o["stop"], furo.open.iloc[0]), "stop"  # inclusive stop ocorrido com o robo desligado
            else:
                bid, _, _ = self.f.cotacao(o["moeda"])
                if agora >= fim:
                    c = self.velas(o["moeda"]); motivo = "tempo"
                    preco = bid if agora - fim < H or fim not in c.index else c.open[fim]
                elif bid <= o["stop"]: preco, motivo = bid, "stop"
            if preco is None: continue
            liq = o["qtd"] * preco * (1 - o["custo"]); self.e["caixa"] += liq; self.e["abertas"].remove(o)
            self.e["fechadas"].append({**{k: o[k] for k in ("ordem", "estrategia", "moeda", "entrada_utc", "preco_entrada")}, "saida_utc": str(agora), "preco_saida": preco,
                "motivo": motivo, "previsto": "alta", "moveu_como_previsto": "sim" if preco > o["preco_entrada"] else "nao", "resultado_usd": round(liq - o["pago"], 4), "retorno": round(liq / o["pago"] - 1, 6)})

    def marcar(self, agora):
        e = self.e; val = 0
        for o in e["abertas"]: val += o["qtd"] * self.f.cotacao(o["moeda"])[0] * (1 - o["custo"])
        e["patrimonio"] = e["caixa"] + val
        dia, sem = f"{agora:%Y-%m-%d}", f"{agora:%G-%V}"
        if e["dia"] != dia: e["dia"], e["ini_dia"] = dia, e["patrimonio"]
        if e["semana"] != sem: e["semana"], e["ini_semana"] = sem, e["patrimonio"]
        e["pico"] = max(e["pico"], e["patrimonio"])
        if rw.queda_exige_stop(self.conta()) and not self.flag.exists():
            self.flag.write_text(f"{agora} queda de 5% desde o pico\n"); self.log_risco(agora, "-", "STOP.flag criado: queda de 5%")

    def conta(self):
        e = self.e
        return rw.Conta(e["patrimonio"], e["caixa"], e["pico"], e["ini_dia"], e["ini_semana"], e["abertas"])

    def amostrar(self, agora):
        """Uma amostra de spread por hora, para a mediana de 7 dias."""
        if not self.est: return
        h = str(agora.floor("h"))
        for s in store.universo():
            a = self.e["spreads"].setdefault(s, [])
            if a and a[-1][0] == h: continue
            try: b, k, _ = self.f.cotacao(s)
            except Exception: continue
            if b > 0 and k > 0: a.append([h, (k - b) / ((k + b) / 2)])
            self.e["spreads"][s] = [x for x in a if T(x[0]) > agora - pd.Timedelta(days=7)]

    def pular(self, agora, est, s, t, oid, motivo):
        self.e["puladas"].append({"ordem": oid, "estrategia": est.ID, "moeda": s, "sinal_utc": str(t + H), "motivo": motivo, "registrado_utc": str(agora), "hold_h": est.HOLD, "stop": est.STOP, "resultado_imaginario": ""})
        self.log_risco(agora, oid, motivo)

    def imaginarias(self, agora):
        """Acompanha o que teria acontecido com os sinais pulados. Nunca mexe no saldo."""
        for p in self.e["puladas"]:
            t = T(p["sinal_utc"])
            if p["resultado_imaginario"] == "" and agora >= t + (p["hold_h"] + 1) * H:
                r = operar(self.velas(p["moeda"]), t, p["hold_h"], p["stop"], store.custo_lado(p["moeda"], 1))
                p["resultado_imaginario"] = "sem dados" if r is None else round(r, 6)

    def entrar(self, agora):
        for est in self.est:
            for s in store.universo():
                try: v = self.velas(s, funding=est.FAMILIA == "funding")
                except Exception: continue
                v = v[v.index + H <= agora]  # so velas FECHADAS
                sig = est.sinais(v).fillna(False)
                for t in v.index[sig.to_numpy(bool)]:
                    oid = f"{est.ID}-{s}-{t:%Y%m%d%H}"
                    if t + H < T(self.e["inicio"]) or oid in self.e["vistos"]: continue
                    self.e["vistos"][oid] = str(agora)
                    if agora - (t + H) > VALIDADE: self.pular(agora, est, s, t, oid, "sinal vencido"); continue
                    if est.ID in self.e["pausadas"]: self.pular(agora, est, s, t, oid, "estrategia pausada"); continue
                    bid, ask, ult = self.f.cotacao(s)
                    if agora - ult > PRECO_VELHO: self.pular(agora, est, s, t, oid, "preco com mais de 60s"); continue
                    c = store.custo_lado(s, 1); stop = ask * (1 - est.STOP)
                    d = rw.avaliar(self.conta(), est.FAMILIA, ask, stop, 2 * c, (ask - bid) / ((ask + bid) / 2), [x[1] for x in self.e["spreads"].get(s, [])], self.flag.exists())
                    if not d.ok: self.pular(agora, est, s, t, oid, d.motivo); continue
                    pago = d.qtd * ask * (1 + c); self.e["caixa"] -= pago
                    self.e["abertas"].append({"ordem": oid, "estrategia": est.ID, "familia": est.FAMILIA, "moeda": s, "entrada_utc": str(agora), "fim": str(t + (1 + est.HOLD) * H),
                        "preco_entrada": ask, "stop": stop, "qtd": d.qtd, "custo": c, "pago": pago, "risco_usd": d.risco_usd})
                    self.salvar()  # grava cada compra na hora: reinicio nao duplica

    def revisar(self):
        for est in self.est:
            f = [x for x in self.e["fechadas"] if x["estrategia"] == est.ID]
            if est.ID in self.e["pausadas"] or not f or len(f) % 20: continue
            u = f[-20:]; ac = sum(x["moveu_como_previsto"] == "sim" for x in u); med = sum(x["retorno"] for x in u) / 20
            if ac < 10 and med < 0: self.e["pausadas"][est.ID] = f"{ac}/20 como previsto, media {med:+.2%}"


def main():
    r = Robo(Feed())
    if not r.est: print("Nenhuma estrategia aprovada em reports/winners.csv. Nada a operar."); return
    while True:
        try: r.volta(); print(f"{r.f.agora():%Y-%m-%d %H:%M} patrimonio ficticio ${r.e['patrimonio']:.2f}, abertas {len(r.e['abertas'])}, puladas {len(r.e['puladas'])}", flush=True)
        except Exception as x:
            print("erro nesta volta:", repr(x), flush=True)
            if "--loop" not in sys.argv: raise
        if "--loop" not in sys.argv: return
        time.sleep(60)


if __name__ == "__main__":
    from feed import Feed
    main()
