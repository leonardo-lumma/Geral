import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "risk"))
import pytest, risk_wall as rw

def conta(**k): return rw.Conta(**{**dict(patrimonio=10000, caixa=10000, pico=10000, inicio_dia=10000, inicio_semana=10000, abertas=[]), **k})
def av(c, fam="liquidacao", **k): return rw.avaliar(c, fam, 100, k.pop("stop", 92), 0.003, **k)
ab = lambda f, r=50: {"familia": f, "risco_usd": r}

def test_tamanho_perde_no_maximo_meio_por_cento():
    d = av(conta()); assert d.ok and d.qtd * (100 - 92 + 0.3) == pytest.approx(50)
def test_duas_estrategias_da_mesma_familia_dividem_o_limite():
    d = av(conta(abertas=[ab("liquidacao")])); assert not d.ok and "familia" in d.motivo
    assert av(conta(abertas=[ab("funding")])).ok
@pytest.mark.parametrize("c,k,motivo", [
    (dict(abertas=[ab(x) for x in "abc"]), {}, "risco total"),
    (dict(abertas=[ab(x, 1) for x in "abcd"]), {}, "4 operacoes"),
    (dict(patrimonio=9900), {}, "diaria"),
    (dict(patrimonio=9750, inicio_dia=9750), {}, "semanal"),
    (dict(patrimonio=9500, inicio_dia=9500, inicio_semana=9500), {}, "5%"),
    ({}, dict(stop_flag=True), "STOP.flag"),
    ({}, dict(stop=100), "stop valido"),
    (dict(caixa=100), {}, "caixa"),
    ({}, dict(spread=0.0031, spreads_7d=[0.001] * 30), "spread acima"),
    ({}, dict(spread=0.001, spreads_7d=[0.001] * 5), "insuficiente")])
def test_cada_limite_recusa(c, k, motivo):
    d = av(conta(**c), **k); assert not d.ok and motivo in d.motivo and d.qtd == 0
