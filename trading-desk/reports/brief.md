# Nota do turno: 1º de janeiro de 2027 (rodada manual)

**1 ideia nova, 1 enterrada. Nenhuma estratégia aprovada; nada operando em papel.** Total até hoje: 6 ideias, 6 no cemitério.

- **Mercado (20h48 UTC):** nenhum fato relevante nas 2h anteriores. EOS sem preço (negociação parada); calendário de eventos vazio.
- **Rompimento de 28 dias** (comprar quando o preço passa a máxima de 28 dias): nota 10/12, mas só 9 de 20 subiram (mínimo 12) e a mediana foi -1,01% já com custos. Foi melhor que momentos comuns (-3,23%), mas ainda perde dinheiro.
- Os 25% ocultos do histórico continuam fechados.

**Decidido pelo dono em 1º de janeiro:** corrigir o teste dos gêmeos para ignorar só o próprio evento original. Feito; nenhum limite de aprovação mudou.

## Trilha 2: tendência lenta (testada a pedido do dono)
**Reprovada por pouco.** Nov/2017 a jun/2025, com custos:

| | lucro | por ano | Sharpe | queda máxima |
|---|---|---|---|---|
| Tendência lenta | +650% | +30,2% | 1,04 | 43,5% |
| Segurar bitcoin | +1.411% | +42,7% | 0,86 | 83,2% |
| Mesma exposição média, sem regra (informativo) | +367% | +22,3% | 0,92 | 43,4% |

Limite de queda: 41,6%. A proteção veio de ficar menos investido (36% em média), não da regra. Período oculto fechado. Total: 7 ideias, 7 no cemitério.

## Pedido do dono: "ganhar pouco, mas todo dia"
- **Dólar da madrugada** (USDT/BRL): nota 7/12, enterrada. Só 69 sinais em 4 anos e meio. Total: 8 ideias, 8 no cemitério.
- **Distorção do bitcoin em reais** (BTC/BRL x BTC/USDT x USDT/BRL), 1 minuto de livro ao vivo: melhor caso +0,026%, contra cerca de 0,30% de taxas. Inviável.
- **Demonstração, não é candidata** (`lab/ganha_todo_dia.py`): comprar BTC e só vender com 0,3% de lucro, fev/2021 a jun/2025. 228 vendas, todas no lucro; mesmo assim lucro em só 49 de 1.611 dias, 846 dias preso e queda de 77%.
- **Fila do próximo turno:** vencimento de contratos.

## ReinforcedAverageStrategy, a melhor de 41 do GitHub (testada a pedido do dono)
**Reprovada.** Nota 8/12; testada só como diagnóstico. Reprodução do teste publicado: +113% e 335 operações, contra +126,5% e 328.

| Nossas 20 moedas | lucro (custo nosso) | lucro (só taxa de 0,1%) | segurar BTC |
|---|---|---|---|
| Fev/2021 a mai/2023, antes do teste publicado | -70,0% | -55,7% | -17,9% |
| Jun/2023 a mai/2025, período publicado | +60,1% | +109,3% | +287,4% |
| Tudo, fev/2021 a jun/2025 | -53,8% | -9,7% | +223,3% |

Queda máxima de 88,1% (81,4% só com a taxa). Falharia nos três critérios. Total: 9 ideias, 9 no cemitério; 4 testadas com dados. Período oculto nunca aberto.
