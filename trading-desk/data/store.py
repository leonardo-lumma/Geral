"""Carrega dados. A parte oculta (ultimos 25%) so abre pelo backtest final."""
import json
from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
CFG = json.loads((RAIZ / "config.json").read_text())
CORTE = pd.Timestamp(CFG["corte_oculto"], tz="UTC")


def universo():
    return json.loads((RAIZ / "data/universo.json").read_text())


def _ler(pasta, nome):
    p = RAIZ / "data" / pasta / f"{nome}.pkl"
    return pd.read_pickle(p) if p.exists() else None


def pesquisa(moedas=None):
    """{moeda: DataFrame 1h} so com os primeiros 75%."""
    out = {}
    for s in moedas or universo():
        df = _ler("research", s)
        if df is not None and len(df):
            assert df.index.max() < CORTE, "dado oculto vazou para a pesquisa"
            out[s] = df
    return out


def completo_exame_final(token):
    """Pesquisa + oculto. Uso exclusivo de backtest/backtest.py --final."""
    if token != "EXAME-FINAL":
        raise PermissionError("dados ocultos: use backtest/backtest.py <id> --final")
    out = {}
    for s in universo():
        partes = [d for d in (_ler("research", s), _ler("hidden", s)) if d is not None and len(d)]
        if partes:
            out[s] = pd.concat(partes).sort_index()
    return out


def custo_lado(simbolo, mult=None):
    """Taxa + slippage de UM lado, em fracao do preco."""
    sl = CFG["slippage_normal"]
    mult = CFG["multiplicador_slippage"] if mult is None else mult
    return CFG["taxa_por_lado"] + mult * sl.get(simbolo, sl["default"])
