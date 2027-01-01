import sys; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "backtest"), str(R / "lab")]
import numpy as np, pandas as pd, pytest
from comum import carregar
import carteira as k
I = pd.date_range("2020-01-01", periods=400, tz="UTC"); M = ["BTCUSDT", "ETHUSDT"]
def px(a): return pd.DataFrame({m: a for m in M}, index=I)
def w(v): return pd.DataFrame(v, index=I, columns=M, dtype=float)

def test_preco_parado_so_perde_o_custo():
    p = px(100.0); c, n, pago, _ = k.simular(w(.5), p, p, I[1], I[-1]); assert n == 2 and c.iloc[-1] == pytest.approx(1 - .0016, abs=1e-5)
def test_executa_so_no_dia_seguinte():
    p = px(np.r_[np.full(200, 100.0), np.full(200, 200.0)]); a = w(0.0); a.iloc[199:] = .5  # decide no dia 199, salto na abertura do 200
    assert k.simular(a, p, p, I[1], I[-1])[0].iloc[-1] < 1  # nao captura o salto
def test_nunca_alavanca_e_zera_quando_manda():
    rng = np.random.default_rng(0); p = px(100 * np.exp(np.cumsum(rng.normal(0, .05, 400)))); a = w(.5); a.iloc[300:] = 0
    c, *_ = k.simular(a, p, p, I[1], I[-1]); assert c.iloc[305:].nunique() == 1
def test_criterios():
    b = dict(lucro=1, sharpe=.5, queda=.8); ok = dict(lucro=.1, sharpe=.6, queda=.4)
    assert k.julgar(ok, b) == []; assert len(k.julgar(dict(lucro=-.1, sharpe=.4, queda=.5), b)) == 3
def test_regra_fica_fora_na_queda_e_nao_espia():
    e = carregar("tendencia_lenta"); rng = np.random.default_rng(2)
    p = px(100 * np.exp(np.cumsum(rng.normal(0, .03, 400)))); k.checar_sem_futuro(e, p); x = e.pesos(p).dropna(); assert x.sum(axis=1).max() <= 1
    q = px(100 * np.exp(-.01 * np.arange(400) + rng.normal(0, .001, 400))); assert (e.pesos(q).dropna() == 0).all().all()
def test_ensaio_do_exame_final_com_dados_inventados(monkeypatch):
    rng = np.random.default_rng(3); C = k.store.CORTE; serie = lambda i: pd.DataFrame({"open": (x := 100 * np.exp(np.cumsum(rng.normal(0, .01, len(i))))), "close": x}, index=i)
    monkeypatch.setattr(k.pd, "read_pickle", lambda p: serie(pd.date_range(end=C - pd.Timedelta(days=1), periods=300, freq="D")))
    falhas, txt = k.final(carregar("tendencia_lenta"), {m: serie(pd.date_range(C, periods=24 * 200, freq="h")) for m in M})
    assert "2025-07-01 a 2026-01-16" in txt and "mesma exposicao" in txt and isinstance(falhas, list)
def test_soma_das_fatias_nunca_passa_da_conta():
    rng = np.random.default_rng(4); p = px(100 * np.exp(np.cumsum(rng.normal(0, .08, 400)))); _, _, _, expo = k.simular(w(.5), p, p, I[1], I[-1]); assert expo <= 1.0
