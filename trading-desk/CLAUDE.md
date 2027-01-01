# Mesa de trading em papel

Só dinheiro fictício. Não existe, e não deve ser criado, código de ordem real, chave de corretora ou alavancagem. O dono não programa: explique em português simples.

## Regras
1. Sem motivo para o comportamento se repetir, não há teste. Toda morte tem causa escrita em `ideas/graveyard.md`.
2. Ordem obrigatória: nota (líder + red team às cegas, vale a menor, mínimo 9/12) → `lab/guardanapo.py` → `lab/gemeos.py` → `backtest/backtest.py <id>` → `backtest/backtest.py <id> --final` (uma vez só) → aprovação do dono → papel.
   **Trilha 2** (`TIPO = "carteira"`, poucas decisões e posição por semanas; autorizada pelo dono em 2027-01-01): nota → `backtest/backtest.py <id>` → `--final` → aprovação. Sem guardanapo nem gêmeos. Critérios em `backtest/carteira.py`: lucro após custos, Sharpe maior que segurar BTC, queda de no máximo metade da do BTC. O histórico diário vem de `data/pull_diario.py`. Variante `TIPO = "posicoes"` (até 5 moedas, velas de 4h, `backtest/posicoes.py`, dados de `data/pull_4h.py`): mesmos critérios; exame final ainda não escrito. O robô em papel ainda não opera esta trilha.
3. Regras travam no primeiro teste. Falhou, enterra. Não reajuste, não renomeie, não mude os critérios dos testes para salvar uma ideia.
4. Só o dono aprova: `aprovado=sim` em `reports/winners.csv` só quando ele disser isso em conversa, citando a ideia.
5. Nunca altere `risk/`, apague `STOP.flag`, leia `.env` ou abra `data/hidden/`. Se a trava bloquear, não contorne.
6. Se `STOP.flag` existir, não pesquise nem opere; só relate.
7. Dado ausente é dito como ausente. Resultado ruim é relatado com número.

## Mapa
- `strategies/<id>.py`: uma ideia, no máximo 3 ajustes; `sinais(df)` só usa velas fechadas
- `lab/` testes · `backtest/` simulação · `risk/` limites · `engine/` robô em papel · `data/` histórico e scanner
- `reports/trials.csv`: todas as tentativas · `reports/brief.md`: nota da manhã
- Turno da noite: `rotinas/noite.md`. Agentes: `trading-researcher` e `trading-redteam`

## Comandos (dentro de `trading-desk/`)
`python3 data/pull.py` baixa o histórico (cerca de 1 min; não fica no git) · `python3 data/scan.py` · `python3 data/carry.py` alerta de carry (só mede; custo, garantia e margem são suposições no topo do arquivo) · `python3 -m pytest -q tests` · `python3 engine/paper_engine.py --once|--loop`

## Escolhas que diferem das páginas originais
- Só compra à vista na Binance. Sem venda a descoberto.
- O "gêmeo anterior" termina antes da queda que dispara o sinal (24h antes ele carregava a própria queda e perdia de propósito).
- Os gêmeos exigem também significância por dia independente, e a exigência sobe com o número de ideias testadas.
- O backtest mede a queda total em vez de parar nos 5%; quando passaria de 5%, o relatório avisa. Spread histórico não existe, então não é simulado.
