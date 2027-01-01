import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lab"))
import pandas as pd; from comum import H, sobrepoe
T = pd.Timestamp("2024-01-10", tz="UTC"); I = lambda *x: pd.DatetimeIndex(x)

def test_evento_original_nao_descarta_o_gemeo():
    assert not sobrepoe(I(T), T + 24 * H, T, 72 * H)
def test_outro_evento_real_ainda_descarta():
    assert sobrepoe(I(T, T + 30 * H), T + 24 * H, T, 72 * H)
