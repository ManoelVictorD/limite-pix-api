# Objetivo de nível de serviço (SLO)

Serviço: API e CLI locais sem estado, com demo estática publicada no
GitHub Pages em https://manoelvictord.github.io/limite-pix-api/, sem
servidor de dados e sem coleta. Disponibilidade é do processo de quem
hospeda a biblioteca; o compromisso deste repositório é a demo no ar,
o cálculo correto com fonte dentro do frescor e o CI verde no HEAD
publicado, medido pelo que o repositório já roda.

## Indicadores e alvos

| Indicador | Como mede | Alvo |
|---|---|---|
| Disponibilidade da demo | Health-check horário em `.github/workflows/uptime.yml` (cron `7 * * * *`): HTTP 200 com o título esperado e `security.txt` respondendo 200 | 99,5% das verificações do mês aprovadas |
| Correção do conteúdo | Gate de frescor (`scripts/frescor_check.py`) com validade de 30 dias da fonte da regra; vencida, o CI reprova | 100% dos deploys com fonte dentro da validade |
| Peso e velocidade | `scripts/perf_budget.py`: demo total em gzip até 60.000 bytes e núcleo com p95 até 50 ms em 200 amostras | 100% dos deploys dentro do teto |
| Qualidade do deploy | CI e workflow de Pages verdes no HEAD publicado, incluindo testes, fuzz e console silencioso | Nenhum deploy com CI vermelho |
| RTO de rollback | Drill exercitado `scripts/drill_rollback.py` no CI (job `drill-rollback`): falha injetada, detecção pelo health-check e republicação do artefato anterior, com registro em `docs/DRILL-ROLLBACK.md` | Mecanismo de retorno em até 60 segundos da detecção à página saudável |

## Orçamento de erro

A janela é o mês civil. Com verificação de hora em hora, um mês tem
cerca de 730 verificações; o alvo de 99,5% admite no máximo 3
verificações reprovadas no mês (cerca de 3,6 horas de
indisponibilidade detectada). Estourado o orçamento, restaurar e
entender a causa vem antes de qualquer mudança nova de conteúdo, e a
ocorrência entra no registro de incidente
(`docs/INCIDENT-RESPONSE.md`).

## Limites honestos da medição

A sonda é horária e externa (runner do GitHub Actions): prova que a
demo respondeu naquela hora, não mede latência de usuário real nem
cobre queda entre duas verificações. A biblioteca e a CLI locais não
entram no orçamento de disponibilidade: rodam na máquina de quem usa,
e o compromisso delas é o contrato provado na suíte. O drill de
rollback foi exercitado em 21/12/2026 com RTO medido e roda no CI a
cada push; registro em `docs/DRILL-ROLLBACK.md`.

## Encerramento gracioso, registro de 2026-12-28, ESP-10

O comando servir sobe o uvicorn com prazo de drenagem de 12 segundos: ao receber SIGTERM ou SIGINT, o servidor para de aceitar conexão nova, termina o cálculo em andamento e só então encerra; o que passar do prazo é fechado à força pelo próprio uvicorn.

Números próprios: cálculo em memória sobre os lançamentos da requisição, sem banco e sem fila, então 12 segundos cobrem a requisição mais pesada aceita sem segurar a troca de versão no contêiner. Gatilho de revisão: se a API ganhar persistência ou chamada a serviço externo, o prazo é remedido contra a latência real dessa chamada.

## Quando chamar uma pessoa (ESP-20, 2026-12-29)

Acorda uma pessoa a resposta que liberar para uso imediato valor que
a regra do período noturno, do fim de semana ou do feriado manda
reter, ou que reter sem data de liberação o que já devia estar livre.
Urgência: quem recebe Pix à noite decide pagamento com esse número, e
número errado vira compra negada ou compromisso assumido sem fundo.
Ação possível: corrigir a janela ou o calendário, republicar e
repetir a consulta de prova. Impacto visível: o valor errado aparece
na resposta da API e na demonstração. Lentidão sem erro de valor fica
na fila de melhoria, com o orçamento de erro medindo.
