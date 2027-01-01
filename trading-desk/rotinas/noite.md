# Turno da noite

Trabalhe em `trading-desk/`, no ramo `claude/blissful-darwin-sd2yl5` (`git pull` antes). Leia `CLAUDE.md`. Seja econômico.

1. Se `STOP.flag` existir, pule para o passo 6 e diga por quê.
2. Se `data/research/` não existir, rode `python3 data/pull.py`. Se faltar `data/research/BTCUSDT_1d.pkl` e a ideia for da trilha 2, rode `python3 data/pull_diario.py`. Rode `python3 data/scan.py`.
   Rode sempre `python3 data/carry.py` (mesmo com `STOP.flag`: ele só mede). Se sair `ALERTA DE CARRY (NOVO)`, abra o resumo com isso e mande uma notificação com a ferramenta PushNotification: onde, ganho líquido e quanto rende o dinheiro parado. Se for `(continua)`, só cite no resumo. Sem alerta, uma linha basta. É aviso, não recomendação de compra.
3. Se houver estratégia com `aprovado=sim`, rode `python3 engine/paper_engine.py --once` e resuma operações, puladas e falhas.
4. Pesquise **no máximo 1 ideia nova** (no domingo, até 3), de um comportamento que não esteja no cemitério. Parta das lacunas: `ideas/graveyard.md`, `reports/skipped.csv`, `reports/scan.json`. Sem ideia boa, não invente: escreva "nenhuma". Registre a nota do líder em `ideas/inbox.md` antes de chamar o red team.
5. Passe a ideia pelas etapas da regra 2 do `CLAUDE.md`, na ordem, parando na primeira falha. A nota do red team é feita pelo agente `trading-redteam`, sem mostrar a nota do líder.
6. Reescreva `reports/brief.md`: o que aconteceu, o que morreu e por quê, e no máximo 3 decisões para o dono.
7. Faça commit e push nesse ramo. Responda com o resumo em até 8 linhas.

Nunca marque `aprovado=sim`, nunca mude risco nem critérios.
