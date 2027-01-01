"""Velas de 4h, so pesquisa. Aquecimento desde out/2020. SOL e AVAX entram apenas para reproduzir o teste publicado."""
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from pull import klines
from store import CORTE, RAIZ, universo

def main():
    meses = [str(p) for p in pd.period_range("2020-10", CORTE.tz_localize(None) - pd.Timedelta(days=1), freq="M")]
    with ThreadPoolExecutor(24) as ex:
        for s in universo() + ["SOLUSDT", "AVAXUSDT"]:
            d = pd.concat([x for x in ex.map(lambda m: klines(s, "4h", m), meses) if x is not None]).sort_index()
            d = d[~d.index.duplicated()]; d[d.index < CORTE].to_pickle(RAIZ / f"data/research/{s}_4h.pkl")
    print("velas de 4h prontas")

if __name__ == "__main__": main()
