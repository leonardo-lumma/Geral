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
