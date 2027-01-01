import json, sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "data"))
import pytest, carry

def test_conta_do_ganho_liquido():
    assert carry.liquido(0.029, 365) == pytest.approx(2.0)      # (2,9% - 0,3%) / 1,3
    assert carry.liquido(0.003, 30) == 0 and carry.liquido(-0.01, 30) < 0
def test_so_alerta_acima_do_dinheiro_parado_mais_a_margem():
    assert carry.decidir(18.7, 13.65) and not carry.decidir(18.6, 13.65) and not carry.decidir(99, None)
def test_alerta_novo_so_na_primeira_vez_e_falha_de_fonte_vira_ausente(tmp_path, monkeypatch, capsys):
    (tmp_path / "reports").mkdir(); monkeypatch.setattr(carry, "RAIZ", tmp_path); monkeypatch.setattr(carry, "HIST", tmp_path / "reports/h.csv")
    monkeypatch.setattr(carry, "referencias", lambda: ({"CDI": 13.65}, []))
    def caiu(a): raise ConnectionError
    monkeypatch.setattr(carry, "b3", lambda a: ([{"onde": "B3 X", "medido_em": "-", "dias": 30, "bruto": .05, "ref": "CDI"}], [])); monkeypatch.setattr(carry, "dolar", caiu)
    ler = lambda: json.loads((tmp_path / "reports/carry.json").read_text())
    carry.main(); a = ler(); assert a["alerta"] and a["alerta_novo"] and "dolar: ConnectionError" in a["ausente"]
    carry.main(); b = ler(); assert b["alerta"] and not b["alerta_novo"]
