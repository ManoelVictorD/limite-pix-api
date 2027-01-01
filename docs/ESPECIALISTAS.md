# Especialistas por disciplina do limite-pix-api

Vereditos conferidos na passada ESP-01 a ESP-07 de 21/12/2026, com a
numeração do ROSTER oficial (ESP-01 produto, ESP-02 arquitetura,
ESP-03 UX/UI, ESP-04 front-end, ESP-05 back-end/API, ESP-06
dados/BI, ESP-07 mobile, e assim por diante até ESP-21). A versão de
nascimento trazia os códigos fora do ROSTER; a evidência foi
preservada e redistribuída para o departamento certo nesta passada.
Amarração: árvore resultante desta passada, marcada pela tag v1.0.0
e pela release com SBOM; push novo invalida o veredito afetado.
Departamento sem superfície é N/A declarado com o motivo, nunca
pulado.

- ESP-01 Produto/requisitos: PASSA. Dor, persona, JTBD, North Star,
  métrica de guarda e critérios de aceite em `docs/PRODUTO.md`, com
  fonte primária e vigência declarada antes de 01/03/2027.
- ESP-02 Arquitetura de software: PASSA. Núcleo puro em
  `src/limite_pix_api/core` com API, CLI e demo finas por cima,
  decisão em `docs/architecture.md` e ADR 0001.
- ESP-03 UX/UI/design system: PASSA. Identidade de talão de caixa
  com tokens versionados e objeto assinatura, a régua da janela, em
  `docs/DESIGN.md`; QA visual com baselines nos 3 tamanhos.
- ESP-04 Front-end: PASSA. Demo sem innerHTML, CSP e cabeçalhos,
  axe sem critical ou serious, foco visível, alvo de toque de 44 px
  e console silencioso.
- ESP-05 Back-end/API: PASSA. FastAPI com OpenAPI, ETag, erro sem
  eco, rate limit, validação no servidor e contêiner sem privilégio
  somente leitura, contrato provado em `tests/test_api.py`.
- ESP-06 Dados/BI: PASSA. Regra e feriados com fonte, data e
  frescor de 30 dias que reprova ao vencer, dicionário em
  `docs/DICIONARIO-DE-DADOS.md` e contrato de dados executável.
- ESP-07 Mobile/PWA: PASSA. Demo responsiva na matriz de 320 a
  1920 px sem rolagem horizontal; PWA instalável e share_target N/A
  justificados em `docs/MOBILE.md`.
- ESP-08 Desktop: N/A. Sem aplicativo desktop; API, CLI e demo web
  cobrem a superfície.
- ESP-09 IoT/embarcado: N/A. Sem firmware nem hardware.
- ESP-10 Cloud/DevOps/SRE: PASSA. Pages com uptime horário, SLO com
  alvo numérico e orçamento de erro em `docs/SLO.md` (correção de
  2026-12-21 pós-verificação cética), rollback e runbook em `docs/`,
  workflows por SHA com actions.lock. Drill de rollback exercitado
  em 21/12/2026 15:40: falha injetada no artefato `demo/` do Pages,
  detecção pelo health-check, retorno ao artefato anterior e RTO
  medido de 0,004 segundos, dentro do alvo de 60 segundos do SLO;
  script `scripts/drill_rollback.py` rodando no CI (job
  `drill-rollback`) e saída real registrada em
  `docs/DRILL-ROLLBACK.md`.
- ESP-11 Segurança ofensiva: PASSA. DAST ZAP contra a demo com
  `fail_action: true`, gate de alerta alto e regras justificadas,
  fuzz de 6000 entradas (passada ESP-08 a ESP-14 de 21/12/2026,
  13:30).
- ESP-12 Segurança defensiva/AppSec: PASSA. CodeQL e Semgrep como
  segunda SAST que reprova em severidade ERROR (job `semgrep` no CI,
  21/12/2026, 13:30), pip-audit, revisão de dependências bloqueante,
  Dependabot com cooldown de 7 dias e secret scanning com push
  protection no repositório.
- ESP-13 Privacidade/LGPD/governança de IA: PASSA. Sem coleta e sem
  dado pessoal persistido, auditoria só com rota, status e duração,
  `PRIVACY.md`.
- ESP-14 QA/testes: PASSA. Unidade, integração, contrato, fuzz,
  mutação dirigida com break de 100 e regressão visual versionada.
- ESP-15 Performance: PASSA. Orçamento executável em
  `scripts/perf_budget.py`, demo leve em gzip e núcleo com p95
  medido, fonte do sistema e zero imagem pesada na demo.
- ESP-16 Acessibilidade: PASSA. Pular para a calculadora, foco
  visível, aria-busy no carregando e movimento reduzido respeitado.
- ESP-17 Código limpo/higiene: PASSA. Ruff, formatação e mypy que
  reprovam no CI, materiais sem travessão.
- ESP-18 Documentação/DX: PASSA. README com exemplo executável,
  matriz de testes, design, produto e dicionário de dados.
- ESP-19 Release/supply chain: PASSA. Release fechada por tag com
  SBOM SPDX e atestação em `.github/workflows/release.yml`, actions
  por SHA com actions.lock, Socket e Scorecard.
- ESP-20 Observabilidade/incidente: PASSA. Uptime horário da demo,
  issue de alerta, security.txt publicado e `docs/RUNBOOK.md`.
- ESP-21 Dados/ML/IA: N/A. Nenhum modelo ou inferência neste
  produto; o cálculo é regra determinística com fonte oficial.

## ESP-20, runbook no detector endurecido (2026-12-23)

Veredito: aprovado após correção. O `docs/RUNBOOK.md` foi completado
na passada especialistas ESP-15 a ESP-21 de 2026-12-23 com os cinco
temas de operação, subida, saúde, diagnóstico, rollback e escalação,
com comandos e caminhos reais desta stack, preservando o conteúdo
válido anterior. Verificação local pela função `runbook_operacao_ok`
do detector endurecido antes do push, sem tema faltante.

## ESP-01 aplicado e verificado em 2026-12-25 (passada das 06:15, grupo E)

ESP-01 produto aplicado e verificado neste commit, filho direto do HEAD
base `083e7bba5e6253d34394d3020bb653e4dd1fca85` relido no remoto antes da edição. As sete práticas do
catálogo ESP-01, incluindo as inserções de 19 a 25/12, estão em
`docs/PRODUTO.md` com conteúdo específico deste produto: feature toggles
com ciclo de vida, árvore de oportunidade e solução com North Star
registrada sem telemetria afirmada, Kano hipotético sem amostra com as
classes obrigatória, desempenho, atrativa, indiferente e reversa, CD3
ordenado, pré-mortem com dono, mapeamento de suposições com teste do
quadrante importante sem evidência e mapa de impacto com ator, impacto,
entregável e suposição testável. Nenhum número, usuário, métrica ou
amostra inventado: hipótese registrada como hipótese. Vereditos
existentes das demais disciplinas preservados sem alteração nesta passada.

## ESP-01 Produto: passada de 28/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `06ae1ded8a6168aa08d65a93432fdd5417fb7ec4` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 28/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, as duas práticas que completam as nove do catálogo ESP-01 neste repo: teste de porta falsa com candidata específica do produto, ponto de entrada honesto, hipótese e limiar de decisão definidos antes da exposição, registro do resultado declarado como não executado até a janela rodar e retirada do artefato ao fim da janela; e sensibilidade de preço de Van Westendorp com conceito precificado e unidade de cobrança declarados antes da coleta, quatro perguntas abertas, respostas fora da ordem crescente contadas e tratadas por critério declarado, curvas acumuladas e faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal, com ponto de indiferença e ponto ótimo só como referência de percepção e decisão final cruzada com custo, margem e teste real de compra. Nenhum número, usuário, métrica, amostra ou preço inventado como fato; hipótese e estimativa registradas como tais. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-08 a ESP-14, passada de 2026-12-28, frente B

Vereditos amarrados ao HEAD base `dfb423bb4ed3325da28b1e9ebea1440c320e22a7` relido no remoto antes da edição. ESP-08 N/A nomeado: API em Python sem desktop Electron. ESP-09 N/A nomeado: nenhum firmware ou dispositivo, o cálculo é serviço HTTP e CLI. ESP-10 PASSA: uvicorn com drenagem de 12 segundos nas opções do comando servir, provado por teste. ESP-11 N/A nomeado após busca no código: nenhuma rota redireciona por parâmetro e a demonstração não aceita destino externo. ESP-12 PASSA: docs/BUILD-CONFIG.md com a construção da API e da imagem. ESP-13 PASSA: encarregado do artigo 41 indicado no PRIVACY.md, com o fluxo sem persistência fundamentado. ESP-14 PASSA: teste de lista de verificação sobre o cálculo do teto noturno e de fim de semana.

## ESP-15 a ESP-21 (2026-12-29)

| Prática | Veredito | Registro |
|---|---|---|
| ESP-15 imagem responsiva | N/A | Demonstração sem imagem de conteúdo |
| ESP-16 título por vista | PASSA | Título descritivo da demonstração conferido |
| ESP-17 exceção não ignorada | PASSA | Recusa do fuzz justificada no lugar |
| ESP-18 ambiente documentado | PASSA | .env.example completado e .gitignore fechado |
| ESP-19 revisão de dependência | PASSA | Severidade alta acrescentada ao workflow |
| ESP-20 alerta acionável | PASSA | Critério próprio no docs/SLO.md |
| ESP-21 esquema de dados de modelo | N/A | Janela do Pix por regra, sem modelo |

A demonstração do talão é texto e tabela montados no navegador, sem
imagem de conteúdo: a captura que existe no repositório é registro
visual de teste, fora da página, então srcset não se aplica
(ESP-15). O título da demonstração já pergunta quanto do Pix da
noite dá para usar agora, descritivo e único na vista única
(ESP-16). No alvo de fuzz, a recusa prevista de entrada inválida
ganhou justificativa escrita no próprio bloco, deixando claro que é
o comportamento sob teste (ESP-17). O .env.example foi completado
com o caminho alternativo dos dados e a variável da QA, e o
.gitignore passou a cobrir as variantes do .env mantendo o exemplo
versionado (ESP-18). O workflow de revisão de dependência ganhou o
bloqueio em severidade alta que faltava, com ação fixada por SHA
completo e disparo só em pull request (ESP-19). O critério de
chamado do SLO trata do valor liberado ou retido contra a regra da
janela (ESP-20). O cálculo é regra da resolução sobre horário e
calendário, sem modelo treinado, portanto sem esquema de dados de
treino ou de serviço (ESP-21).

## ESP-01 Produto: passada de 30/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `a13ae0bd44e4fedb45f65ddebd48e70855b7a828` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 30/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, a prática que faltava neste repo segundo a matriz da passada de 29/12/2026: análise conjunta de escolha com atributos e níveis reais do produto, combinações proibidas declaradas antes da coleta, tarefa repetida de escolha entre perfis completos com opção de nenhum, hipótese declarada, perfil e tamanho de amostra alvo como estimativa de coleta, utilidades parciais e importância relativa só após a coleta, simulação só dentro dos níveis testados e decisão cruzada com custo de entregar cada nível e teste real de compra ou uso. Registro declarado não executado e sem coleta até 30/12/2026; nenhum número, usuário, métrica, demanda ou preço inventado como fato. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-01 Produto: passada de 31/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `36d6ed5a5e402e542d7e84dc1bafddce16ff60d4` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 31/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, a prática que faltava neste repo para fechar as onze práticas ESP-01: priorização MoSCoW por prazo fixo com marco de entrega nomeado do próprio produto, requisitos reais classificados em Must Have, Should Have, Could Have e Won't Have this time com justificativa por item, Must Have só no indispensável com teto de sessenta por cento do esforço da janela, Could Have em torno de vinte por cento como contingência, exclusão registrada do que ficou fora, escopo cedendo antes do prazo e reclassificação só com registro. Nenhum cliente, demanda, usuário, métrica ou preço inventado como fato. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-01 Produto: passada de 01/01/2027

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `b908f85bb16f39398bd315b87f1136f9efd8cbca` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 01/01/2027 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, o que faltava neste repo para fechar as treze práticas ESP-01: pontuação RICE de iniciativas reais do produto com Reach, Impact, Confidence e Effort declarados como estimativa de planejamento, fórmula, ordenação resultante e limiar de corte, e OKR com objetivo qualitativo e resultados-chave mensuráveis com linha de base honesta do estado atual verificável e meta. Nenhum cliente, demanda, usuário ou métrica inventado como fato. Vereditos existentes das demais disciplinas preservados sem alteração.
