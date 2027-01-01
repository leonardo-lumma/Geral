"""Baixa o historico publico da Binance (data.binance.vision) e separa 75% / 25%.

Universo = as N moedas com MAIOR VOLUME em janeiro/2021, escolhidas pelo que se
sabia na epoca; o historico usado comeca em fevereiro. Assim entram tambem as que quebraram ou foram deslistadas.
"""
import io, json, re, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, requests
from store import RAIZ, CFG, CORTE

BASE = "https://data.binance.vision/"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
COLS = ["t", "open", "high", "low", "close", "volume", "ct", "quote", "n", "tb", "tq", "ig"]
FORA = re.compile(r"(UP|DOWN|BULL|BEAR)USDT$")
ESTAVEIS = {"USDC", "TUSD", "PAX", "BUSD", "USDS", "USDSB", "SUSD", "DAI", "UST", "EUR", "GBP", "AUD", "PAXG", "BKRW"}
ses = requests.Session()
ses.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=32, max_retries=4))


def baixar(caminho):
    r = ses.get(BASE + caminho, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    return z.read(z.namelist()[0])


def klines(sim, intervalo, mes):
    b = baixar(f"data/spot/monthly/klines/{sim}/{intervalo}/{sim}-{intervalo}-{mes}.zip")
    if b is None:
        return None
    d = pd.read_csv(io.BytesIO(b), header=None, names=COLS)
    d = d[pd.to_numeric(d.t, errors="coerce").notna()].astype({"t": "int64"})
    t = d.t.where(d.t < 10**14, d.t // 1000)  # a partir de 2025 vem em microssegundos
    d.index = pd.to_datetime(t, unit="ms", utc=True)
    return d[["open", "high", "low", "close", "volume", "quote"]].astype(float)


def funding(sim, mes):
    b = baixar(f"data/futures/um/monthly/fundingRate/{sim}/{sim}-fundingRate-{mes}.zip")
    if b is None:
        return None
    d = pd.read_csv(io.BytesIO(b))
    idx = pd.to_datetime(d.calc_time, unit="ms", utc=True).dt.floor("h")
    return pd.Series(d.last_funding_rate.astype(float).values, index=idx)


def escolher_universo():
    sims, marca = [], ""
    while True:
        r = ses.get(S3, params={"delimiter": "/", "prefix": "data/spot/monthly/klines/", "marker": marca}, timeout=60)
        r.raise_for_status()
        achados = re.findall(r"<Prefix>data/spot/monthly/klines/([^/<]+)/</Prefix>", r.text)
        sims += achados
        if "<IsTruncated>true" not in r.text:
            break
        marca = f"data/spot/monthly/klines/{achados[-1]}/"
    sims = [s for s in set(sims) if s.endswith("USDT") and not FORA.search(s) and s[:-4] not in ESTAVEIS]
    with ThreadPoolExecutor(32) as ex:
        ds = list(ex.map(lambda s: klines(s, "1d", "2021-01"), sims))
    vol = {s: d.quote.sum() for s, d in zip(sims, ds) if d is not None and len(d) >= 28}
    print(f"{len(sims)} pares USDT, {len(vol)} ja existiam em jan/2021")
    return sorted(vol, key=vol.get, reverse=True)[: CFG["n_moedas"]]


def main():
    up = RAIZ / "data/universo.json"
    if not up.exists():
        up.write_text(json.dumps(escolher_universo(), indent=1))
    uni = json.loads(up.read_text())
    meses = [str(p) for p in pd.period_range(CFG["historico_inicio"], pd.Timestamp(CFG["historico_fim"]) - pd.Timedelta(days=1), freq="M")]
    for p in ("research", "hidden"):
        (RAIZ / "data" / p).mkdir(exist_ok=True)
    with ThreadPoolExecutor(32) as ex:
        for s in uni:
            k = [x for x in ex.map(lambda m: klines(s, "1h", m), meses) if x is not None]
            f = [x for x in ex.map(lambda m: funding(s, m), meses) if x is not None]
            d = pd.concat(k).sort_index()
            d = d[~d.index.duplicated()]
            if s == "LUNAUSDT":
                d = d[:"2022-05-13"]  # depois disso o mesmo nome passou a ser outra moeda
            if f:
                fs = pd.concat(f).sort_index()
                d["funding"] = fs[~fs.index.duplicated()].reindex(d.index)
            else:
                d["funding"] = float("nan")
            d[d.index < CORTE].to_pickle(RAIZ / f"data/research/{s}.pkl")
            d[d.index >= CORTE].to_pickle(RAIZ / f"data/hidden/{s}.pkl")
            buracos = (d.index.to_series().diff() > pd.Timedelta(hours=1)).sum()
            print(f"{s:10s} {d.index[0]:%Y-%m-%d} -> {d.index[-1]:%Y-%m-%d} velas={len(d)} buracos={buracos} funding={d.funding.notna().sum()}", flush=True)


if __name__ == "__main__":
    main()
