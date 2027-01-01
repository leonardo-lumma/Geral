import json, sys; from pathlib import Path; from types import SimpleNamespace
RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "engine"), str(RAIZ / "lab")]
import pandas as pd, pytest, paper_engine as pe
H = pd.Timedelta(hours=1); T0 = pd.Timestamp("2026-12-01 12:00", tz="UTC")

class FeedFalso:
    def __init__(self): self.t, self.px, self.atraso, self.sinal, self.low = T0, 100.0, 0, [T0], {}
    def agora(self): return self.t
    def cotacao(self, s): return self.px * .9999, self.px * 1.0001, self.t - pd.Timedelta(seconds=self.atraso)
    def velas(self, s, funding=False):
        i = pd.date_range(self.t.floor("h") - 200 * H, self.t.floor("h"), freq="h")
        d = pd.DataFrame({c: 100.0 for c in ("open", "high", "low", "close", "volume")}, index=i)
        for k, v in self.low.items():
            if k in d.index: d.loc[k, "low"] = v
        d["sig"] = d.index.isin(self.sinal) & (s == "BTCUSDT"); return d

def est(id_="x"): return SimpleNamespace(ID=id_, FAMILIA="liquidacao", HOLD=24, STOP=.08, sinais=lambda v: v.sig)
@pytest.fixture
def f(monkeypatch):
    monkeypatch.setattr(pe.store, "universo", lambda: ["BTCUSDT", "ETHUSDT"]); return FeedFalso()
def robo(f, p, *e):
    r = pe.Robo(f, p, list(e) or [est()])
    if not r.arq.exists(): r.e["spreads"] = {s: [[str(T0 - k * H), .0002] for k in range(30, 0, -1)] for s in ("BTCUSDT", "ETHUSDT")}
    return r
def abrir(f, p, *e):
    r = robo(f, p, *e); r.volta(); f.t = T0 + H + pd.Timedelta(minutes=1); r.volta(); return r

def test_opera_sai_no_tempo_e_ignora_vela_aberta(f, tmp_path):
    r = robo(f, tmp_path); f.t = T0 + H / 2; r.volta(); assert not r.e["abertas"]  # vela ainda aberta
    f.t = T0 + H * 1.05; r.volta(); assert len(r.e["abertas"]) == 1
    f.t, f.px = T0 + 25 * H, 110.0; r.volta(); x = r.e["fechadas"][0]
    assert x["motivo"] == "tempo" and x["resultado_usd"] > 0 and r.e["caixa"] == pytest.approx(10000 + x["resultado_usd"], abs=.001)
def test_reinicio_nao_duplica(f, tmp_path):
    abrir(f, tmp_path)
    for _ in range(3): r = robo(f, tmp_path); r.volta()
    assert len(r.e["abertas"]) == 1 and not r.e["puladas"]
def test_queda_de_energia_logo_apos_a_compra(f, tmp_path, monkeypatch):
    r = robo(f, tmp_path); r.volta(); f.t = T0 + H * 1.05
    monkeypatch.setattr(r, "revisar", lambda: (_ for _ in ()).throw(RuntimeError("caiu")))
    with pytest.raises(RuntimeError): r.volta()
    r2 = robo(f, tmp_path); r2.volta(); assert len(r2.e["abertas"]) == 1
def test_preco_velho_pula(f, tmp_path):
    f.atraso = 61; r = abrir(f, tmp_path); assert not r.e["abertas"] and "60s" in r.e["puladas"][0]["motivo"]
def test_sinal_vencido_vira_imaginario_sem_mexer_no_saldo(f, tmp_path):
    r = robo(f, tmp_path); r.volta(); f.t = T0 + 3 * H; r.volta(); assert r.e["puladas"][0]["motivo"] == "sinal vencido"
    f.t = T0 + 27 * H; r.volta(); assert r.e["puladas"][0]["resultado_imaginario"] < 0 and r.e["caixa"] == 10000
def test_sinais_duplicados_da_mesma_familia(f, tmp_path):
    r = abrir(f, tmp_path, est("a"), est("b")); assert len(r.e["abertas"]) == 1 and "familia" in r.e["puladas"][0]["motivo"]
def test_stop_flag_bloqueia_entrada_mas_nao_a_saida(f, tmp_path):
    r = abrir(f, tmp_path); r.flag.touch(); f.sinal.append(T0 + 2 * H); f.t, f.px = T0 + 3 * H + pd.Timedelta(minutes=1), 91.0
    r.volta(); assert r.e["fechadas"][0]["motivo"] == "stop" and not r.e["abertas"] and "STOP.flag" in r.e["puladas"][0]["motivo"]
def test_stop_atingido_com_o_robo_desligado(f, tmp_path):
    abrir(f, tmp_path); f.low[T0 + 4 * H] = 80.0; f.t = T0 + 9 * H; r = robo(f, tmp_path); r.volta()
    assert r.e["fechadas"][0]["preco_saida"] == pytest.approx(r.e["fechadas"][0]["preco_entrada"] * .92)
def test_queda_de_5_por_cento_cria_stop_flag(f, tmp_path):
    r = robo(f, tmp_path); r.e["caixa"] = 9500; r.volta(); assert r.flag.exists()
def test_pausa_apos_20_operacoes_ruins(f, tmp_path):
    r = robo(f, tmp_path); r.e["fechadas"] = [{"estrategia": "x", "moveu_como_previsto": "nao", "retorno": -.01}] * 20; r.revisar(); assert "x" in r.e["pausadas"]
