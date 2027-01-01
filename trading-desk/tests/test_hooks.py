import json, subprocess, sys; from pathlib import Path
import pytest
G = Path(__file__).resolve().parent.parent / "hooks/guard.py"
def cod(tool, **i): return subprocess.run([sys.executable, G], input=json.dumps({"tool_name": tool, "tool_input": i}), text=True, capture_output=True).returncode
R = "/home/user/Geral/trading-desk/"
@pytest.mark.parametrize("t,i", [
    ("Read", dict(file_path=R + "data/hidden/BTCUSDT.pkl")), ("Bash", dict(command="python3 -c \"import pandas; pandas.read_pickle('data/hidden/BTCUSDT.pkl')\"")),
    ("Bash", dict(command="python3 -c \"store.completo_exame_final('x')\"")), ("Edit", dict(file_path=R + "risk/risk_wall.py")), ("Write", dict(file_path=R + "risk/novo.py")),
    ("Bash", dict(command="sed -i s/0.005/0.05/ risk/risk_wall.py")), ("Bash", dict(command="cd trading-desk && rm -f STOP.flag")), ("Bash", dict(command="echo x > risk/risk_wall.py")),
    ("Read", dict(file_path="/home/user/Geral/.env")), ("Bash", dict(command="cat .env"))])
def test_bloqueia(t, i): assert cod(t, **i) == 2
@pytest.mark.parametrize("t,i", [
    ("Bash", dict(command="touch STOP.flag")), ("Bash", dict(command="python3 backtest/backtest.py x --final")), ("Bash", dict(command="cat risk/risk_wall.py")),
    ("Read", dict(file_path=R + "risk/risk_wall.py")), ("Edit", dict(file_path=R + "strategies/a.py")), ("Bash", dict(command="python3 data/pull.py; rm -f /tmp/x")), ("Edit", dict(file_path="/home/user/Geral/outro/hidden/x.py"))])
def test_libera(t, i): assert cod(t, **i) == 0
