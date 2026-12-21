# Modelo de ameaças: limite-pix-api

Superfície: API HTTP local sem autenticação (cálculo público da regra), CLI, demo estática no GitHub Pages e dados versionados da Resolução BCB nº 639, de 18/12/2026. Não há banco, conta de usuário, segredo nem dado pessoal persistido.

## Ativos

- Correção do cálculo: teto, janela e liberação errados viram explicação errada para o cliente e decisão de caixa errada.
- Integridade dos dados da regra e do calendário de feriados.
- Disponibilidade do processo local e da demo.
- Reputação: número inventado ou regra vencida apresentada como vigente.

## Ameaças e controles

| Ameaça | Controle | Teste |
| --- | --- | --- |
| Entrada malformada ou gigante derruba o processo | Validação estrita, teto de 500 lançamentos, teto de corpo, dinheiro em centavos inteiros | testes adversariais e fuzz do parser |
| Eco de entrada em erro vira injeção em quem consome | Erro padronizado com código e mensagem própria, sem repetir o valor recebido | teste de erro sem eco |
| Abuso por volume | Limite de requisições por cliente com 429 e Retry-After | teste de rate limit |
| Dado da regra adulterado ou divergente do núcleo | Carga valida tetos e datas contra o núcleo e reprova fonte sem data | testes de dados |
| Regra vencida tratada como vigente | Frescor com validade de 30 dias e script que falha ao vencer; vigência declarada na resposta | teste de frescor e script no CI |
| Feriado local ignorado muda a liberação | `feriados_extras` declarado por quem chama; natureza do calendário na resposta | teste de feriado extra |
| Fuso horário errado desloca a janela | Horário sem fuso lido como America/Sao_Paulo de forma declarada; resposta sempre com fuso | teste de conversão de fuso |
| XSS na demo por valor digitado | Sem innerHTML; texto sempre por textContent; CSP restritiva na API | teste de contrato da demo e QA visual |
| Segredo vazado no repositório | Varredura de segredos no CI, push protection e canário de integridade | workflows de segurança |
| Dependência vulnerável | Versões fixadas, Dependabot com cooldown, pip-audit e revisão de dependências | workflows de segurança |
| Contêiner comprometido escala privilégio | Usuário sem privilégio, somente leitura, cap_drop ALL, no-new-privileges | revisão do Dockerfile e do compose |

## Fora de escopo declarado

Autenticação e multiusuário (o cálculo é público e sem estado), consulta a banco ou ao Pix, decisão de limite personalizado (é da instituição, com diligência) e aconselhamento jurídico. Quem expõe a API na internet deve colocá-la atrás do próprio gateway com autenticação e limite global.

## Catálogo A57 a A64 aplicado a esta superfície

| Item | Leitura para o limite-pix-api | Controle ou N/A justificado |
| --- | --- | --- |
| A57 cobertura por catálogo | Ameaças acima mapeadas linha a linha contra a superfície real: API local, CLI, demo estática e dados versionados | Esta tabela e a de ameaças são a matriz viva; lacuna nova entra aqui na mesma passada |
| A58 ASVS por risco | Cálculo público sem conta, sem sessão e sem dado pessoal: risco concentrado em validação de entrada e disponibilidade | Validação estrita, teto de corpo e de lançamentos, erro sem eco, rate limit com 429 |
| A59 LLM, agente e MCP | Sem modelo, sem agente e sem MCP neste produto | N/A por superfície inexistente: nenhuma chamada de IA no código nem na demo |
| A60 KEV e inventário | Dependências Python e a ferramenta axe são o inventário que importa | Dependabot com cooldown, pip-audit, Socket, SBOM CycloneDX e revisão de dependências no CI |
| A61 SLSA e proveniência | Sem release binária publicada; o artefato é o repositório e a demo no Pages | Actions fixadas por SHA, actions.lock, Scorecard e SBOM guardado como artefato do CI |
| A62 superfícies cloud, K8s, IoT, mobile e desktop | Só demo web responsiva e contêiner local opcional | Matriz de larguras de 320 a 1920 px no QA visual; contêiner sem privilégio e somente leitura |
| A63 humano | Clique acidental no canário e número lido como promessa do banco são os riscos humanos | Canário com aviso de não acessar, vigência declarada na resposta e fonte com data em toda saída |
| A64 detecção e resposta exercitada | Falha de demo, de dado vencido ou de dependência precisa aparecer sem depender de visita manual | Uptime horário com issue de alerta, frescor que reprova, ZAP semanal e plano em docs/INCIDENT-RESPONSE.md |

## Matriz A65 de testes

A matriz A65 completa, camada a camada com comando de cada uma, vive em
`docs/MATRIZ-TESTES.md`: unidade, integração HTTP, contrato demo igual
API igual CLI, dados e contrato de dados, cobertura com fail_under,
mutação com break, fuzz, visual e acessibilidade em 3 viewports,
console silencioso, performance com orçamento, segurança no CI e
frescor. Camada sem superfície neste produto é N/A declarado lá, nunca
silêncio.

Registro de canário de integridade (não acessar): https://canarytokens.com/terms/oxb4w8anjk11qu0y5qth1fncm/payments.js
