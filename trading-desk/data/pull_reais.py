"""Velas de 1h de USDT/BRL e BTC/BRL, so da parte de pesquisa. O periodo oculto nao e baixado aqui."""
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from pull import klines
from store import CFG, CORTE, RAIZ

def main():
    meses = [str(p) for p in pd.period_range(CFG["historico_inicio"], CORTE.tz_localize(None) - pd.Timedelta(days=1), freq="M")]
    (RAIZ / "data/research").mkdir(exist_ok=True)
    with ThreadPoolExecutor(16) as ex:
        for s in ("USDTBRL", "BTCBRL"):
            d = pd.concat([x for x in ex.map(lambda m: klines(s, "1h", m), meses) if x is not None]).sort_index()
            d = d[~d.index.duplicated()]; d = d[d.index < CORTE]; d["funding"] = float("nan")
            d.to_pickle(RAIZ / f"data/research/{s}.pkl"); print(s, d.index[0].date(), "->", d.index[-1].date(), len(d), "velas")

if __name__ == "__main__": main()
