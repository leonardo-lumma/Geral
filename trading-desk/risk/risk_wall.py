"""Muro de risco. Python puro, sem IA. Toda entrada passa por aqui.

O Claude nao pode alterar esta pasta (ver .claude/settings.json e hooks/guard.py).
"""
from dataclasses import dataclass, field

POR_TRADE = 0.005        # 0,5% da conta por operacao
POR_FAMILIA = 0.005      # mesma causa = mesmo limite de 0,5%
TOTAL_ABERTO = 0.015     # todas as operacoes abertas somadas: 1,5%
MAX_ABERTAS = 4
TRAVA_DIA = 0.01         # perdeu 1% no dia UTC: sem novas entradas
TRAVA_SEMANA = 0.025     # perdeu 2,5% na semana: sem novas entradas
QUEDA_STOP = 0.05        # 5% abaixo do pico: cria STOP.flag
MULT_SPREAD = 3          # spread acima de 3x a mediana de 7 dias: pula
MIN_AMOSTRAS_SPREAD = 24 # sem mediana confiavel ainda: pula
EPS = 1e-9


@dataclass
class Conta:
    patrimonio: float
    caixa: float
    pico: float
    inicio_dia: float
    inicio_semana: float
    abertas: list = field(default_factory=list)  # dicts: familia, risco_usd


@dataclass
class Decisao:
    ok: bool
    motivo: str
    qtd: float = 0.0
    risco_usd: float = 0.0


def queda_exige_stop(c):
    return c.patrimonio <= c.pico * (1 - QUEDA_STOP) + EPS


def avaliar(c, familia, entrada, stop, custo_ida_volta, spread=None, spreads_7d=None, stop_flag=False):
    """custo_ida_volta em fracao do preco. spreads_7d=None so no backtest (nao ha historico de spread)."""
    nao = lambda m: Decisao(False, m)
    if stop_flag:
        return nao("STOP.flag ativo")
    if queda_exige_stop(c):
        return nao("queda de 5% desde o pico")
    if not (0 < stop < entrada):
        return nao("sem stop valido abaixo da entrada")
    if c.patrimonio <= c.inicio_dia * (1 - TRAVA_DIA) + EPS:
        return nao("trava diaria: -1%")
    if c.patrimonio <= c.inicio_semana * (1 - TRAVA_SEMANA) + EPS:
        return nao("trava semanal: -2,5%")
    if len(c.abertas) >= MAX_ABERTAS:
        return nao("ja ha 4 operacoes abertas")
    if spreads_7d is not None:
        v = sorted(spreads_7d)
        if len(v) < MIN_AMOSTRAS_SPREAD or spread is None:
            return nao("historico de spread insuficiente")
        med = (v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2
        if spread > MULT_SPREAD * med + EPS:
            return nao("spread acima de 3x a mediana")
    risco = POR_TRADE * c.patrimonio
    if sum(o["risco_usd"] for o in c.abertas if o["familia"] == familia) + risco > POR_FAMILIA * c.patrimonio * 1.001:
        return nao("familia ja usa o limite de 0,5%")
    if sum(o["risco_usd"] for o in c.abertas) + risco > TOTAL_ABERTO * c.patrimonio * 1.001:
        return nao("risco total aberto passaria de 1,5%")
    qtd = risco / (entrada - stop + custo_ida_volta * entrada)
    if qtd * entrada * (1 + custo_ida_volta) > c.caixa:
        return nao("faltaria caixa (sem alavancagem)")
    return Decisao(True, "aprovada", qtd, risco)
