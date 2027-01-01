"""Registra as notas (lider e red team). Vale a menor; abaixo de 9/12 a ideia morre. Uso: nota.py <id> <lider> <redteam> "motivo" """
import sys
from comum import *
id_, l, r, motivo = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
est = carregar(id_); exigir_regra_travada(est); ok = min(l, r) >= 9
txt = f"lider {l}, red team {r}, vale {min(l, r)}/12. {motivo}"
registrar(est, "nota", ok, txt)
if not ok: enterrar(est, "nota", txt + " Nunca testada com dados.")
print("SEGUE" if ok else "ENTERRADA", id_, txt)
