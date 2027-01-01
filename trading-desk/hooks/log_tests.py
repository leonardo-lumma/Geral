"""Depois de cada comando de teste, anota que ele rodou. Tentativa descartada tambem conta."""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path
cmd = str((json.load(sys.stdin).get("tool_input") or {}).get("command", ""))
if re.search(r"python3?\s+\S*(guardanapo|gemeos|backtest)\.py|pytest", cmd):
    with (Path(__file__).resolve().parent.parent / "reports/test_log.txt").open("a") as f:
        f.write(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} {' '.join(cmd.split())[:300]}\n")
