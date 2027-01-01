"""Alerta de carry: comprar bitcoin a vista e vender o mesmo valor em futuro. So mede e avisa; nao opera.

ALERTA quando o ganho LIQUIDO estimado passa do dinheiro parado (CDI em reais, titulo dos EUA em dolar) por MARGEM pontos ao ano.
"""
import csv, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd, requests

RAIZ = Path(__file__).resolve().parent.parent
MARGEM = 5.0          # pontos ao ano acima do dinheiro parado
CUSTO = 0.003         # suposicao: 0,3% somando compra, venda e as duas pontas do futuro
CAPITAL = 1.3         # suposicao: 30% a mais parado como garantia do futuro
DIAS_PERPETUO = 90    # prazo para diluir o custo no contrato sem vencimento
HIST = RAIZ / "reports/carry_historico.csv"
ses = requests.Session(); ses.mount("https://", requests.adapters.HTTPAdapter(max_retries=3))


def pegar(url, **p):
    r = ses.get(url, params=p, timeout=20); r.raise_for_status(); return r.json()


def liquido(bruto, dias):
    """bruto: diferenca futuro/a vista no periodo (fracao). Devolve % ao ano sobre TODO o dinheiro preso."""
    return (bruto - CUSTO) / CAPITAL * 365 / dias * 100


def decidir(liq, ref):
    return bool(ref is not None and liq > ref + MARGEM)


def referencias():
    out, falta = {}, []
    try: out["CDI"] = float(pegar("https://api.bcb.gov.br/dados/serie/bcdata.sgs.4389/dados/ultimos/1", formato="json")[0]["valor"])
    except Exception as x: falta.append(f"CDI: {type(x).__name__}")
    try:
        r = ses.get("https://fred.stlouisfed.org/graph/fredgraph.csv", params={"id": "DTB3", "cosd": str((pd.Timestamp.now() - pd.Timedelta(days=20)).date())}, timeout=20); r.raise_for_status()
        out["titulo EUA 3m"] = float([l.split(",")[1] for l in r.text.split()[1:] if l.split(",")[1] not in ("", ".")][-1])
    except Exception as x: falta.append(f"titulo EUA: {type(x).__name__}")
    return out, falta


def b3(agora):
    """Futuro BIT contra BTC/BRL da Binance no MESMO minuto do ultimo pregao (mediana das 10h as 18h)."""
    base = "https://cotacao.b3.com.br/mds/api/v1/"; out, falta = [], []
    for x in pegar(base + "DerivativeQuotation/BIT")["Scty"]:
        if x["mkt"]["cd"] != "FUT": continue
        try: f = pegar(base + "DailyFluctuationHistory/" + x["symb"])["TradgFlr"]; pts = f["scty"]["lstQtn"]; dia = f["date"]
        except Exception: falta.append(f"B3 {x['symb']}: sem negocios no ultimo pregao"); continue
        d0 = pd.Timestamp(dia, tz="America/Sao_Paulo"); dias = (pd.Timestamp(x["asset"]["AsstSummry"]["mtrtyCode"], tz="America/Sao_Paulo") - d0).days
        if agora - d0 > pd.Timedelta(days=6): falta.append(f"B3 {x['symb']}: pregao de {dia}, velho demais"); continue
        if dias < 15: continue
        ini = d0 + pd.Timedelta(hours=10)
        k = pegar("https://data-api.binance.vision/api/v3/klines", symbol="BTCBRL", interval="1m", startTime=int(ini.timestamp() * 1000), limit=480)
        vista = {pd.Timestamp(z[0], unit="ms", tz="UTC"): float(z[4]) for z in k if float(z[5]) > 0}  # so minutos com negocio
        r = [p["closPric"] / vista[t] - 1 for p in pts if (t := pd.Timestamp(f"{dia} {p['dtTm']}", tz="America/Sao_Paulo").tz_convert("UTC")) in vista]
        if len(r) < 60: falta.append(f"B3 {x['symb']}: so {len(r)} minutos comparaveis"); continue
        out.append({"onde": f"B3 {x['symb']}", "medido_em": f"pregao {dia}", "dias": dias, "bruto": float(np.median(r)), "ref": "CDI"})
    return out, falta


def dolar(agora):
    out, falta = [], []
    for x in pegar("https://www.deribit.com/api/v2/public/get_book_summary_by_currency", currency="BTC", kind="future")["result"]:
        n = x["instrument_name"].split("-")[1]
        if n == "PERPETUAL" or x["open_interest"] < 10e6 or not x["bid_price"]: continue
        dias = (pd.Timestamp(datetime.strptime(n, "%d%b%y"), tz="UTC") - agora).days
        if dias >= 30: out.append({"onde": f"Deribit BTC {n}", "medido_em": f"{agora:%Y-%m-%d %H:%M} UTC", "dias": dias, "bruto": x["bid_price"] / x["estimated_delivery_price"] - 1, "ref": "titulo EUA 3m"})
    for m in ("BTC", "ETH"):
        j = pegar("https://www.okx.com/api/v5/public/funding-rate-history", instId=f"{m}-USDT-SWAP", limit=100)["data"]
        s = pd.Series({pd.Timestamp(int(x["fundingTime"]), unit="ms", tz="UTC"): float(x["realizedRate"]) for x in j}).sort_index()
        if agora - s.index[-1] > pd.Timedelta(hours=24): falta.append(f"OKX {m}: funding velho"); continue
        porano = lambda d: s[s.index > agora - pd.Timedelta(days=d)].sum() / d * 365
        out.append({"onde": f"OKX {m} perpetuo", "medido_em": "menor entre 7 e 30 dias", "dias": DIAS_PERPETUO, "bruto": min(porano(7), porano(30)) * DIAS_PERPETUO / 365, "ref": "titulo EUA 3m"})
    return out, falta


def main():
    agora = pd.Timestamp.now(tz="UTC"); refs, falta = referencias(); linhas = []
    for nome, f in (("B3", b3), ("dolar", dolar)):
        try: a, b = f(agora); linhas += a; falta += b
        except Exception as x: falta.append(f"{nome}: {type(x).__name__}")
    antes = {}
    if HIST.exists():
        for r in csv.DictReader(HIST.open()): antes[r["onde"]] = r["alerta"]
    for l in linhas:
        ref = refs.get(l["ref"]); l["liquido_aa"] = round(float(liquido(l["bruto"], l["dias"])), 2); l["parado_aa"] = ref
        l["bruto"] = round(float(l["bruto"]), 5); al = decidir(l["liquido_aa"], ref)
        l["alerta"] = "sim" if al else "nao"; l["novo"] = al and antes.get(l["onde"]) != "sim"
    out = {"gerado_utc": f"{agora:%Y-%m-%d %H:%M}", "alerta": any(l["alerta"] == "sim" for l in linhas), "alerta_novo": any(l["novo"] for l in linhas), "margem_exigida_pp": MARGEM, "medidas": linhas, "ausente": falta}
    (RAIZ / "reports/carry.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    novo = not HIST.exists()
    with HIST.open("a", newline="") as f:
        w = csv.writer(f)
        if novo: w.writerow(["utc", "onde", "medido_em", "dias", "bruto", "liquido_aa", "parado_aa", "alerta"])
        for l in linhas: w.writerow([out["gerado_utc"]] + [l[c] for c in ("onde", "medido_em", "dias", "bruto", "liquido_aa", "parado_aa", "alerta")])
    print("ALERTA DE CARRY" + (" (NOVO)" if out["alerta_novo"] else " (continua)") if out["alerta"] else "Sem alerta de carry")
    for l in linhas: print(f"  {l['onde']:22s} {l['dias']:4d} dias  bruto {l['bruto']:+.2%}  liquido {l['liquido_aa']:+6.1f}% a.a.  parado {l['parado_aa']}%  {l['medido_em']}")
    for x in falta: print("  ausente:", x)


if __name__ == "__main__": main()
