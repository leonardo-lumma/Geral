# Cemitério de ideias

Nada daqui volta com outro nome. Leia antes de propor qualquer coisa.

## funding_vendidos
- Comportamento: funding. Com funding muito negativo, quem esta vendido paga a cada 8h. Para parar de pagar, precisa recomprar.
- Gatilho: {'funding_max': -0.0005, 'hold_h': 24, 'stop': 0.08}
- Morreu em: 2027-01-01, etapa **nota**
- Evidencia: lider 10, red team 8, vale 8/12. Funding de 0,05% incentiva, mas nao obriga a recomprar. Nunca testada com dados.

## fim_de_semana
- Comportamento: fim_de_semana. No fim de semana ha poucos compradores e a queda sai exagerada; na segunda os grandes voltam.
- Gatilho: {'queda': 0.05, 'hold_h': 24, 'stop': 0.08}
- Morreu em: 2027-01-01, etapa **nota**
- Evidencia: lider 9, red team 8, vale 8/12. Ninguem e obrigado a comprar na segunda. Nunca testada com dados.

## numero_redondo
- Comportamento: numero_redondo. Muita gente poe stop logo abaixo do numero redondo. O furo dispara essas vendas e, sem mais vendedores, o preco volta.
- Gatilho: {'hold_h': 24, 'stop': 0.05}
- Morreu em: 2027-01-01, etapa **nota**
- Evidencia: lider 9, red team 8, vale 8/12. Concentracao de stops em 20 moedas e suposicao; furo minimo ja dispara. Nunca testada com dados.

## abertura_ny
- Comportamento: sessao. Uma queda na manha de Londres encontra compradores novos quando Nova York abre.
- Gatilho: {'queda': 0.03, 'hold_h': 8, 'stop': 0.04}
- Morreu em: 2027-01-01, etapa **nota**
- Evidencia: lider 8, red team 7, vale 7/12. NY pode continuar a queda; 8h e pouco para pagar custos. Nunca testada com dados.

## liquidacao_rebote
- Comportamento: liquidacao. Corretoras vendem posicoes alavancadas a mercado, sem olhar preco. Acabada a venda forcada, o preco tende a voltar.
- Gatilho: {'queda_1h': 0.04, 'hold_h': 24, 'stop': 0.08}
- Morreu em: 2027-01-01, etapa **gemeos**
- Evidencia: ja com custos: real +0.44% por operacao (n=1530), +0.05% por dia independente (n=331, t=0.1, minimo 2); gemeo antes: real +0.25% x falso -0.79% (n=1351); gemeo 24h depois: real +2.15% x falso -0.32% (n=1126); comprar BTC: real +0.44% x falso -0.12% (n=1530)

## rompimento_28d
- Comportamento: tendencia. Acima da maxima de 28 dias ficam os stops de quem esta vendido, que viram compra a mercado; fundos que seguem tendencia compram aos poucos, por regra, nos dias seguintes.
- Gatilho: {'janela_h': 672, 'hold_h': 72, 'stop': 0.08}
- Morreu em: 2027-01-01, etapa **guardanapo**
- Evidencia: 9/20 subiram; mediana liquida -1.01% contra -3.23% em 20 momentos comuns; 1110 eventos no total
