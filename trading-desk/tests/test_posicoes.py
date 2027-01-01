import sys; from pathlib import Path; from types import SimpleNamespace as N
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "backtest"), str(R / "lab")]
import numpy as np, pandas as pd, pytest
import posicoes as k
I = pd.date_range("2022-01-01", periods=60, freq="4h", tz="UTC")
def velas(c): c = np.asarray(c, float); return pd.DataFrame({"open": c, "high": c, "low": c, "close": c, "volume": 1.0}, index=I)
def est(ent=(), sai=()): return N(ID="t", LUCRO=.5, STOP=.2, sinais=lambda d: (pd.Series(d.index.isin(I[list(ent)]), d.index), pd.Series(d.index.isin(I[list(sai)]), d.index)))
run = lambda e, d, **a: k.simular(e, d, I[0], I[-1] + k.V, custo=lambda s: .001, **a)

def test_entra_e_sai_na_vela_seguinte():
    p = np.full(60, 100.0); p[11:] = 110; p[21:] = 120
    o = run(est([10], [20]), {"A": velas(p)})[1].iloc[0]; assert o.ent == I[11] and o.sai == I[21] and o.ret == pytest.approx(120 / 110 * .999 / 1.001 - 1)
def test_stop_e_lucro():
    for v, m, r in ((50, "stop", -.5), (200, "lucro", 1.0)):
        p = np.full(60, 100.0); p[15:] = v; o = run(est([10]), {"A": velas(p)})[1].iloc[0]; assert o.motivo == m and o.ret == pytest.approx(r, abs=.005)
def test_no_maximo_cinco_vagas_e_sem_alavancar():
    c, ops = run(est([10], [20]), {x: velas(np.full(60, 100.0)) for x in "ABCDEFG"}); assert len(ops) == 5 and c.min() > .99
def test_moeda_deslistada_sai_no_ultimo_preco():
    ops = run(est([10]), {"A": velas(np.full(60, 100.0)).iloc[:30], "B": velas(np.full(60, 1.0))})[1]; assert "deslistada" in set(ops.motivo)
