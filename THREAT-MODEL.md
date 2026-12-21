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

Registro de canário de integridade (não acessar): http://canarytokens.com/terms/oxb4w8anjk11qu0y5qth1fncm/payments.js
