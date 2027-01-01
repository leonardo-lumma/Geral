"""Trava antes de cada ferramenta do Claude. Codigo 2 = bloqueia.

E uma barreira contra descuido, nao um cofre: filtra texto de comandos.
"""
import json, re, sys

d = json.load(sys.stdin); nome = d.get("tool_name", ""); e = d.get("tool_input", {}) or {}
def nao(m): print("Mesa de trading: " + m, file=sys.stderr); sys.exit(2)
caminho = " ".join(str(e.get(k, "")) for k in ("file_path", "path", "notebook_path", "glob", "pattern") if k != "pattern" or nome == "Glob")
cmd = str(e.get("command", "")) if nome == "Bash" else ""
alvo = caminho + " " + cmd
if re.search(r"(data/|trading-desk\S*)hidden(/|\b)", alvo) or re.search(r"EXAME-FINAL|completo_exame_final", cmd):
    nao("dados ocultos so abrem por backtest/backtest.py <id> --final, uma unica vez.")
if re.search(r"(^|[\s/'\"=])\.env(\.\w+)?($|[\s'\";|&)])", alvo): nao("leitura de .env bloqueada.")
if nome in ("Edit", "Write", "NotebookEdit"):
    if re.search(r"trading-desk/risk/|^risk/", caminho): nao("o muro de risco so muda pela mao do dono.")
    if "STOP.flag" in caminho: nao("STOP.flag nao pode ser editado; para criar, use touch.")
ESCREVE = r"(\brm\b|\bmv\b|\bcp\b|\btee\b|\bsed\s+-i|\btruncate\b|\bunlink\b|\bdd\b|\bpatch\b|git\s+(checkout|restore|rm|clean|apply)\b)"
for parte in re.split(r"[;\n]|&&|\|\|", cmd):
    for prot in (r"STOP\.flag", r"(\brisk/|risk_wall)"):
        if re.search(prot, parte) and (re.search(ESCREVE, parte) or re.search(r">\s*\S*" + prot, parte) or re.search(r"(write_text|unlink|os\.remove|open\([^)]*['\"][wa])", parte)):
            nao("nao e permitido apagar STOP.flag nem alterar risk/.")
