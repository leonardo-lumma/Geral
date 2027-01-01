"""Scanner: fatos das ultimas 2h e eventos aprovados das proximas 24h. Grava reports/scan.json. Nao opina."""
import csv, json, sys
from pathlib import Path
import numpy as np, pandas as pd
RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "data"), str(RAIZ / "engine")]
from feed import Feed
import store

def main():
    f = Feed(); agora = f.agora(); fatos, faltas = [], ["liquidacoes: sem total publico confiavel; usamos queda >=4% em 1h com volume >=3x a media de 7 dias"]
    for s in store.universo():
        try:
            _, _, ult = f.cotacao(s); v = f.velas(s)
        except Exception as x: faltas.append(f"{s}: {type(x).__name__}"); continue
        if agora - ult > pd.Timedelta(minutes=10): faltas.append(f"{s}: dado com mais de 10 min, pulada"); continue
        try: v["funding"] = f.velas(s, funding=True).funding
        except Exception: faltas.append(f"{s}: funding ausente")
        v = v[v.index + pd.Timedelta(hours=1) <= agora]; vm = v.volume.rolling(168).mean().shift(1); ret = v.close.pct_change(); base = {"moeda": s, "fonte": "Binance spot"}
        for t in v.index[-2:]:
            if ret[t] <= -0.04 and v.volume[t] >= 3 * vm[t]: fatos.append({**base, "fato": "queda_com_volume", "utc": str(t), "valor": round(ret[t], 4)})
            passo = 10.0 ** np.floor(np.log10(v.close[t])); n = np.floor(v.close[t] / passo) * passo
            if v.low[t] < n < v.close[t]: fatos.append({**base, "fato": "furou_numero_redondo_e_voltou", "utc": str(t), "valor": n})
        fu = v.funding.dropna()
        if len(fu) and abs(fu.iloc[-1]) >= 0.0005: fatos.append({"moeda": s, "fonte": "OKX", "fato": "funding_extremo", "utc": str(fu.index[-1]), "valor": fu.iloc[-1]})
    prox = [r for r in csv.DictReader((RAIZ / "data/calendar.csv").open()) if r["aprovado"] == "sim" and agora <= pd.Timestamp(r["data_utc"], tz="UTC") <= agora + pd.Timedelta(hours=24)]
    if not prox: faltas.append("calendario: nenhum evento aprovado nas proximas 24h")
    out = {"gerado_utc": str(agora), "fatos": fatos, "proximas_24h": prox, "ausente": faltas}
    (RAIZ / "reports/scan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__": main()
