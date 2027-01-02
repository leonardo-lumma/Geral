# Caixa de entrada de ideias

Notas do líder escritas ANTES de qualquer resultado. Ordem: causa / tempo / histórico / espaço (0 a 3 cada). Corte: 9/12. Vale a menor entre líder e red team.

| ideia | família | líder | red team | vale | destino |
|---|---|---|---|---|---|
| liquidacao_rebote | liquidação | 3/3/3/2 = 11 | 2/3/3/2 = 10 | 10 | segue |
| funding_vendidos | funding | 2/3/3/2 = 10 | 1/3/3/1 = 8 | 8 | cemitério |
| fim_de_semana | fim de semana | 2/3/2/2 = 9 | 1/3/2/2 = 8 | 8 | cemitério |
| numero_redondo | número redondo | 2/3/3/1 = 9 | 1/3/3/1 = 8 | 8 | cemitério |
| abertura_ny | sessão | 1/3/3/1 = 8 | 1/2/3/1 = 7 | 7 | cemitério |

Citadas nas páginas, mas **sem dado público confiável aqui** (não testadas, não estimadas): token unlocks e rebalanceamento de índices. Precisam de datas aprovadas por você em `data/calendar.csv`.

## 2027-01-01: rompimento_28d (família: tendência)
Escrito antes de qualquer resultado.
- **Comportamento:** depois de fechar acima da maior máxima de 28 dias, o preço continua subindo por alguns dias.
- **Quem age e por quê:** vendidos têm stop acima da máxima (viram compra forçada); fundos de tendência compram por regra, aos poucos.
- **Gatilho:** vela de 1h fechada acima da máxima das 672 velas anteriores. Entrada na abertura da vela seguinte.
- **Direção e janela:** compra, 72h, stop de 8%.
- **Fonte:** velas de 1h da Binance spot, horário UTC.
- **Prova de que está errada:** comprar 24h depois, ou simplesmente comprar BTC no mesmo momento, rende igual ou mais.
- **Notas** (causa/tempo/histórico/espaço): líder 2/3/2/3 = 10, red team 2/3/2/3 = 10. A nota do líder foi registrada depois de ver a do red team; nas próximas noites, antes.
- **Destino:** cemitério, no guardanapo (9 de 20 subiram).

## 2027-01-01: tendencia_lenta (trilha 2, família: tendência lenta)
Escrito antes de qualquer resultado. Exceção autorizada pelo dono: é parente de `rompimento_28d`, que está no cemitério.
- **Regra:** no fechamento de cada dia (UTC), para BTC e ETH: comprado se o preço está acima do de 84 dias atrás; senão, em dólar. Até metade da conta em cada; a fatia diminui quando a volatilidade de 30 dias passa de 40% ao ano. Execução na abertura do dia seguinte.
- **Quem age e por quê:** reação lenta, imitação e fundos de tendência comprando aos poucos.
- **Critérios (pesquisa e oculto):** lucro após custos; Sharpe maior que o de segurar BTC; queda máxima de no máximo metade da do BTC.
- **Prova de que está errada:** falhar em qualquer um dos três.
- **Ressalvas já conhecidas:** os estudos publicados usam em parte estes mesmos anos, então passar na pesquisa prova pouco. E já se sabe que o bitcoin está hoje bem abaixo de 2025, o que ajuda qualquer regra que saia do mercado: no período oculto, o critério que pesa é o do lucro.
- **Nota do líder** (causa/tempo/histórico/espaço), registrada antes da do red team: 2/3/2/3 = 10.
- **Red team:** 2/3/1/3 = 9 (só 3 ou 4 ciclos independentes). Vale 9: segue.
- **Destino:** cemitério. Passou em lucro e Sharpe; falhou na queda máxima (43,5% contra limite de 41,6%). Período oculto não aberto.

## Fila: vencimento de contratos (pedido do dono em 2027-01-01)
Prioridade do turno desta noite. Calendário público da Deribit (sextas, 08:00 UTC). Cartão e regra serão escritos no turno, antes de qualquer resultado.

## 2027-01-01: dolar_madrugada (trilha 1, mercado: reais)
Escrito antes de qualquer resultado.
- **Comportamento:** o USDT em reais cai fora do pregão e volta quando o dólar da B3 abre.
- **Quem age e por quê:** de noite há poucos compradores; às 9h arbitradores compram o dólar mais barato.
- **Gatilho:** às 8h (Brasília) de dia útil, USDT/BRL pelo menos 0,5% abaixo do preço das 18h do último dia útil. Compra às 8h, vende às 12h, stop de 3%.
- **Fonte:** velas de 1h da Binance. Custo de ida e volta: 0,32% com slippage triplicado.
- **Prova de que está errada:** a queda da madrugada era notícia de verdade (real se valorizando no mundo) e o preço não volta.
- **Nota do líder** (causa/tempo/histórico/espaço), antes da do red team: 2/3/3/1 = 9.
- **Red team:** 1/3/2/1 = 7. **Destino:** cemitério, na nota. Nunca testada com dados de retorno.

## 2027-01-01: media_reforcada (trilha 2, família: tendência por médias)
Pedido do dono: testar a melhor das 41 estratégias gratuitas de um teste publicado. Parente das ideias de tendência do cemitério.
- **Regra:** a da ReinforcedAverageStrategy, sem mudar nenhum número. Até 5 moedas, 20% da conta em cada.
- **Critérios:** os três da trilha 2, de fev/2021 a jun/2025, nas nossas 20 moedas (escolhidas pelo que se sabia em jan/2021).
- **Suspeitas antes do resultado:** foi a melhor de 41 (pode ser sorte); o teste publicado só cobre uma alta (jun/2023 a mai/2025) e usa moedas que já se sabia que tinham dado certo; o autor escreve no código que ela "não funciona tão bem".
- **Nota do líder**, antes da do red team: 2/3/2/3 = 10.
- **Red team:** 2/3/1/2 = 8. **Destino:** cemitério, na nota. Testada mesmo assim como diagnóstico, a pedido do dono: falharia nos três critérios (detalhes em `reports/brief.md`).

## 2027-01-02: vencimento_sexta (trilha 1, família: vencimento de opções)
Escrito antes de qualquer resultado. Pedido do dono.
- **Comportamento:** depois de uma véspera de queda, BTC e ETH se recuperam quando as opções da Deribit vencem.
- **Quem é obrigado e por quê:** quem vendeu opções de venda se protege vendendo a moeda; no vencimento a proteção é desmontada.
- **Gatilho:** sexta-feira, 08:00 UTC (5h de Brasília), com o preço abaixo do de 24h antes. Compra na vela seguinte, segura 24h, stop de 5%.
- **Fonte:** calendário público da Deribit (toda sexta, 08:00 UTC); velas de 1h da Binance.
- **Prova de que está errada:** comprar na quinta ou no sábado, depois de queda igual, rende o mesmo.
- **Ausente:** não temos o volume de opções de cada vencimento, então todas as sextas contam igual.
- **Nota do líder** (causa/tempo/histórico/espaço), antes da do red team: 2/3/2/2 = 9.
- **Red team:** 1/3/2/1 = 7. **Destino:** cemitério, na nota. Nunca testada com dados de retorno.
