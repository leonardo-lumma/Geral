"""Historico DIARIO desde 2017, so da parte de pesquisa (antes do corte). O periodo oculto nao e baixado aqui."""
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from pull import klines
from store import CORTE, RAIZ

def main():
    meses = [str(p) for p in pd.period_range("2017-08", CORTE.tz_localize(None) - pd.Timedelta(days=1), freq="M")]
    (RAIZ / "data/research").mkdir(exist_ok=True)
    with ThreadPoolExecutor(16) as ex:
        for s in ("BTCUSDT", "ETHUSDT"):
            d = pd.concat([x for x in ex.map(lambda m: klines(s, "1d", m), meses) if x is not None]).sort_index()
            d = d[~d.index.duplicated()]; d = d[d.index < CORTE]
            d.to_pickle(RAIZ / f"data/research/{s}_1d.pkl")
            print(s, d.index[0].date(), "->", d.index[-1].date(), len(d), "dias; faltando", (d.index.to_series().diff() > pd.Timedelta(days=1)).sum())

if __name__ == "__main__": main()
