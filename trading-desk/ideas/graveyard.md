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

## tendencia_lenta
- Comportamento: tendencia_lenta. Investidores demoram a reagir e depois seguem uns aos outros; fundos de tendencia compram e vendem aos poucos. Por isso altas e quedas longas tendem a durar.
- Gatilho: {'momento_dias': 84, 'vol_dias': 30, 'vol_alvo': 0.4}
- Morreu em: 2027-01-01, etapa **backtest_pesquisa**
- Evidencia: queda maior que metade da do bitcoin. Periodo 2017-11-10 a 2025-06-30 | ESTRATEGIA: lucro +650.4% (+30.2% a.a.), Sharpe 1.04, queda maxima 43.5%; 402 ordens, custo somado 15.0%, exposicao media 36% | SEGURAR BTC: lucro +1411.2% (+42.7% a.a.), Sharpe 0.86, queda maxima 83.2% | info, segurar BTC+ETH meio a meio: lucro +1045.1% (+37.6% a.a.), Sharpe 0.81, queda maxima 88.7% | info, 1 dia de atraso: lucro +824.3% (+33.8% a.a.), Sharpe 1.11, queda maxima 45.5% | info, mesma exposicao media sem regra: lucro +366.5% (+22.3% a.a.), Sharpe 0.92, queda maxima 43.4% | aviso: passaria da queda de 5% que cria o STOP.flag no muro de risco atual | info, 2017: estrategia +35%, BTC +93% | info, 2018: estrategia -14%, BTC -73% | info, 2019: estrategia +73%, BTC +94% | info, 2020: estrategia +58%, BTC +302% | info, 2021: estrategia +56%, BTC +60% | info, 2022: estrategia -24%, BTC -64% | info, 2023: estrategia +30%, BTC +156% | info, 2024: estrategia +56%, BTC +121% | info, 2025: estrategia -1%, BTC +15%

## dolar_madrugada
- Comportamento: dolar_fora_do_pregao. De noite quase ninguem negocia dolar contra real e o USDT pode cair demais. As 9h o dolar da B3 abre e arbitradores compram o barato ate os precos baterem.
- Gatilho: {'queda': 0.005, 'hold_h': 4, 'stop': 0.03}
- Morreu em: 2027-01-01, etapa **nota**
- Evidencia: lider 9, red team 7, vale 7/12. A arbitragem iguala ao dolar das 9h, nao ao das 18h; a queda pode ser noticia real. So 69 sinais em 4 anos e meio (minimo 120 operacoes). Nunca testada com dados.

## media_reforcada
- Comportamento: tendencia_medias. Mesma causa da tendencia lenta: altas longas continuam porque compradores chegam aos poucos.
- Gatilho: {'ema_curta': 8, 'ema_longa': 21, 'sma_48h': 50}
- Morreu em: 2027-01-01, etapa **nota**
- Evidencia: lider 10, red team 8, vale 8/12. Melhor de 41 (selecao); poucos ciclos independentes; parente das ideias de tendencia enterradas. Reproducao do teste publicado: +113% contra +126,5%, 335 operacoes contra 328. Nunca testada com dados.

## vencimento_sexta
- Comportamento: vencimento_opcoes. Quem vendeu opcoes de venda precisa vender bitcoin para se proteger enquanto o preco cai. No vencimento essa protecao e desmontada por obrigacao, e a pressao de venda some.
- Gatilho: {'queda': 0.0, 'hold_h': 24, 'stop': 0.05}
- Morreu em: 2027-01-02, etapa **nota**
- Evidencia: lider 9, red team 7, vale 7/12. Nada mede se ha mesmo pressao de protecao, e o acerto usa a media das 07:30 as 08:00, entao ela pode acabar antes da entrada. Qualquer queda minima dispara; o efeito pode nao pagar 0,32% de custo. Nunca testada com dados.
