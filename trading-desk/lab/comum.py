"""Pecas usadas por todos os testes."""
import csv, hashlib, importlib.util, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "data"), str(RAIZ / "risk")]
import store  # noqa: E402

H = pd.Timedelta(hours=1)
TRIALS = RAIZ / "reports/trials.csv"


def carregar(id_):
    p = RAIZ / f"strategies/{id_}.py"
    spec = importlib.util.spec_from_file_location(id_, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert len(m.AJUSTES) <= 3, "no maximo 3 ajustes"
    m.ID, m.HASH = id_, hashlib.sha256(p.read_bytes()).hexdigest()[:12]
    if getattr(m, "TIPO", "") == "carteira":  # trilha 2: custo, faixa e criterios travam junto com a regra
        m.HASH = hashlib.sha256(p.read_bytes() + (RAIZ / "backtest/carteira.py").read_bytes() + (RAIZ / "config.json").read_bytes()).hexdigest()[:12]
    if getattr(m, "TIPO", "") == "posicoes":
        m.HASH = hashlib.sha256(b"".join(x.read_bytes() for x in (p, RAIZ / "backtest/posicoes.py", RAIZ / "backtest/carteira.py", RAIZ / "config.json"))).hexdigest()[:12]
    m.HOLD, m.STOP = m.AJUSTES.get("hold_h"), m.AJUSTES.get("stop", getattr(m, "STOP", None))  # a trilha 2 nao usa
    return m


def exigir_regra_travada(est):
    """Depois do primeiro teste as regras nao mudam. Mudou? E outra ideia, com outro nome."""
    if TRIALS.exists():
        for r in csv.DictReader(TRIALS.open()):
            if r["id"] != est.ID and r["hash"] == est.HASH:
                raise SystemExit(f"{est.ID}: copia renomeada de {r['id']}. Recusado.")
            if r["id"] == est.ID and r["hash"] != est.HASH:
                raise SystemExit(f"{est.ID}: regras alteradas depois do primeiro teste ({r['hash']} -> {est.HASH}). Recusado.")


def passou_antes(est, etapa):
    return TRIALS.exists() and any(r["id"] == est.ID and r["hash"] == est.HASH and r["etapa"] == etapa and r["passou"] == "sim" for r in csv.DictReader(TRIALS.open()))


def exigir_etapa(est, etapa):
    if not passou_antes(est, etapa): raise SystemExit(f"Recusado: {est.ID} precisa passar antes em '{etapa}'.")


def dados_de(est):
    """(dados onde o sinal e procurado, dados da comparacao 'comprar bitcoin')."""
    if getattr(est, "MERCADO", "") == "reais": return store.pesquisa(["USDTBRL"]), ("BTCBRL", store.pesquisa(["BTCBRL"])["BTCBRL"])
    d = store.pesquisa(); return {s: d[s] for s in getattr(est, "MOEDAS", d)}, ("BTCUSDT", d["BTCUSDT"])


def t_minimo():
    """Quanto mais ideias testadas, maior a exigencia (Bonferroni, 5%). Nunca abaixo de 2."""
    from statistics import NormalDist
    n = len({r["id"] for r in csv.DictReader(TRIALS.open())}) if TRIALS.exists() else 1
    return max(2.0, NormalDist().inv_cdf(1 - 0.05 / max(n, 1)))


def registrar(est, etapa, passou, resumo):
    novo = not TRIALS.exists()
    with TRIALS.open("a", newline="") as f:
        w = csv.writer(f)
        if novo:
            w.writerow(["utc", "id", "hash", "etapa", "passou", "resumo"])
        w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), est.ID, est.HASH, etapa, "sim" if passou else "nao", resumo])


def enterrar(est, etapa, motivo):
    with (RAIZ / "ideas/graveyard.md").open("a") as f:
        f.write(f"\n## {est.ID}\n- Comportamento: {est.FAMILIA}. {est.CAUSA}\n- Gatilho: {est.AJUSTES}\n"
                f"- Morreu em: {datetime.now(timezone.utc):%Y-%m-%d}, etapa **{etapa}**\n- Evidencia: {motivo}\n")


def checar_sem_futuro(est, dados, n=40):
    """Recalcula o sinal apagando o futuro. Se mudar, a regra espia o futuro."""
    rng = np.random.default_rng(1)
    for s, df in dados.items():
        cheio = est.sinais(df).fillna(False).to_numpy(bool)
        pos = np.flatnonzero(cheio)
        pos = pos[pos > 800]
        am = list(rng.choice(pos, min(3, len(pos)), replace=False)) if len(pos) else []
        am += list(rng.integers(800, len(df), max(1, n // len(dados))))
        for i in am:
            if bool(est.sinais(df.iloc[i - 799 : i + 1]).fillna(False).iloc[-1]) != cheio[i]:
                raise SystemExit(f"{est.ID}: usa dado do futuro em {s} {df.index[i]}")


def sobrepoe(sinais_moeda, falsa, original, hold):
    """A data falsa cai em cima de OUTRO evento real? O proprio evento original nao conta."""
    outros = sinais_moeda[sinais_moeda != original]
    return bool((np.abs(outros - falsa) < hold).any())


def eventos(est, dados):
    """Lista ordenada (hora_do_sinal, moeda). Por moeda, ignora repeticao dentro do hold."""
    out = []
    for s, df in dados.items():
        livre = None
        for t in df.index[est.sinais(df).fillna(False).to_numpy(bool)]:
            if livre is None or t >= livre:
                out.append((t, s))
                livre = t + est.HOLD * H
    ordem = {s: i for i, s in enumerate(dados)}
    return sorted(out, key=lambda e: (e[0], ordem[e[1]]))


def operar(df, t_ent, hold, stop, custo):
    """Compra na ABERTURA de t_ent; sai no stop ou na abertura de t_ent+hold. Retorno liquido, ou None sem dados.

    stop=None desliga o stop (prova do guardanapo mede so o movimento).
    """
    i = df.index.get_indexer([t_ent])[0]
    if i < 0:
        return None
    j = df.index.searchsorted(t_ent + hold * H)
    if j >= len(df):
        if df.index[-1] - t_ent < pd.Timedelta(hours=1):
            return None
        j = len(df) - 1
    o, l = df.open.to_numpy(), df.low.to_numpy()
    ent, sai = o[i], o[j]
    if stop is not None:
        nivel = ent * (1 - stop)
        hit = np.flatnonzero(l[i:j] <= nivel)
        if len(hit):
            sai = min(nivel, o[i + hit[0]])
    return sai * (1 - custo) / (ent * (1 + custo)) - 1
