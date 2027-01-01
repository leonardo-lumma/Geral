"""Roda o backtest de pesquisa numa ideia JA enterrada, so para informacao. Nao promove nada nem abre dados ocultos."""
import sys
from comum import *
sys.path.insert(0, str(RAIZ / "backtest"))
import backtest as b
est = carregar(sys.argv[1]); exigir_regra_travada(est); b.exigir_etapa = lambda *a: None
falhas, txt = b.pesquisa(est)
registrar(est, "diagnostico", False, "so informativo. " + txt)
print("Falharia em:", falhas or "nada"); print(txt.replace(" | ", "\n"))
