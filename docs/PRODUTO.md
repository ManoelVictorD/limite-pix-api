# Produto

Quem paga: desenvolvedor de fintech, conta digital, e-commerce e sistema
de caixa que recebe Pix fora do horário comercial. Dor: a partir de
01/03/2027 o dinheiro recebido à noite, no fim de semana e em feriado só
pode ser usado até o teto, e o cliente vai perguntar quanto está retido e
quando libera (análise de mercado de 19/12/2026). Hoje a regra é escrita
à mão em cada sistema, sem calendário de feriados nem janela consistente.
Saldo que parece travado sem explicação vira reclamação e perda de
confiança no Pix.

MVP entregue: API local com cálculo por janela fundida, feriados
nacionais e bancários calculados, feriado local por parâmetro, limite
personalizado declarado, adesão antecipada, simulação de pagamento,
OpenAPI, ETag, auditoria sem dado pessoal, CLI e demo com o mesmo
núcleo. Diferente de simulador de Pix e de prazo de devolução: esta
calcula o teto de uso do dinheiro recebido.

## Persona

Desenvolvedora ou desenvolvedor de fintech, conta digital, e-commerce
ou sistema de caixa que recebe Pix fora do horário comercial e
precisa responder quanto do dinheiro dá para usar agora, quanto fica
retido e quando libera, sem escrever a regra à mão em cada tela.

## Produto, persona e métricas (ESP-01)

Jobs-to-be-done (JTBD): Quando o Pix cai à noite, no fim de semana ou
em feriado, quero calcular disponível, retido e liberação pela
Resolução BCB nº 639 com um núcleo só, para a API, a CLI e a demo
responderem o mesmo número e o cliente entender o saldo.

Métrica North Star: Cálculos conferidos com janela, teto e liberação
explicados, iguais na API, na CLI e na demo, sem dado pessoal
persistido.

Métrica de guarda: Nenhum cálculo trata saldo anterior como consumo
do teto, nenhuma janela colada é separada e nenhum resultado sai sem
fonte, data de conferência e frescor válido.

## Critérios de aceite

- Sexta 21h até segunda 6h conta como uma janela só, com feriado na
  segunda empurrando a liberação para o primeiro dia útil seguinte.
- Teto de R$ 7 mil para pessoa natural e R$ 30 mil para pessoa
  jurídica não autorizada, com adesão antecipada e limite
  personalizado declarado.
- Erro sem eco de entrada, rate limit e cabeçalhos na API, com
  OpenAPI e ETag.
- Demo responsiva acessível por teclado, com o mesmo núcleo da API.
- Regressão coberta por teste automatizado no CI, incluindo fuzz e
  mutação.

## ESP-01 Produto: feature toggles com ciclo de vida (2026-12-25)

Nenhum toggle de experimento ativo hoje, sem hipótese de experimento ligada e sem métrica de guarda coletada. Todo toggle novo nasce registrado com tipo (release, experimento, operação com kill switch ou permissão), dono, prazo de remoção e teste nos dois estados antes de ligar. Experimento só liga com hipótese e métrica de guarda escritas antes. Fonte: Hodgson e Fowler, Feature Toggles, martinfowler.com.

Toggle nomeado no desenho: adesão antecipada ao teto antes de 01/03/2027, tipo permissão, dono mantenedor, remoção após a obrigatoriedade virar padrão, teste nos dois estados (sem adesão e com adesão). Kill switch de operação: frescor vencido bloqueia a resposta em vez de calcular com regra velha.

## ESP-01 Produto: árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): cálculos conferidos com janela, teto e liberação explicados, iguais na API, na CLI e na demo, sem dado pessoal persistido, definição registrada sem telemetria coletada hoje e medição apenas local quando houver.

Oportunidades a partir da dor real:
- dinheiro recebido à noite, no fim de semana e em feriado só pode ser usado até o teto a partir de 01/03/2027
- saldo que parece travado sem explicação vira reclamação e perda de confiança no Pix
- regra escrita à mão em cada tela erra a janela colada de sexta 21h até segunda 6h
- feriado na segunda, saldo anterior e pagamento agendado mudam a conta e são esquecidos

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| núcleo testado único para API, CLI e demo, com janela fundida, feriados calculados e fonte com frescor que falha alto | adotada | mesmo número nas três superfícies, sem regra reescrita por tela |
| simulador de Pix genérico sem teto de uso | descartada | não responde quanto dá para usar agora nem quando libera |
| regra copiada em cada sistema cliente | descartada | é justamente a escrita à mão que erra a janela colada |
| consulta ao saldo real da conta do cliente | descartada | exigiria credencial e dado pessoal para cálculo que a entrada declarada resolve |

Hipótese: explicar janela, teto e liberação junto ao número faz o cliente entender o saldo retido sem abrir reclamação. Teste de suposição: pessoa recebe o exemplo de sexta 21h e explica por que libera na segunda às 6h; limiar hipotético de citar a janela fundida sem ajuda. Sem amostra coletada.

## ESP-01 Produto: Kano (hipótese, sem amostra)

Classificação hipotética de produto, sem questionário aplicado, sem par funcional e disfuncional coletado e sem coeficiente inventado. Regra de decisão: funcionalidade da classe obrigatória incompleta reprova o lançamento; item das classes indiferente e reversa só permanece ou é recusado com a justificativa registrada na tabela. Fonte: Kano, Seraku, Takahashi e Tsuji, Attractive Quality and Must-Be Quality, 1984.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| janela colada de sexta 20h até segunda 6h contada como uma só | obrigatória | separar a janela erra teto e liberação |
| saldo anterior inteiro fora do consumo do teto | obrigatória | consumir o teto com saldo antigo retém dinheiro indevido |
| fonte, data de conferência e frescor que falha alto ao vencer | desempenho | regra rastreável gera resposta confiável |
| feriados nacionais e bancários calculados, feriado local por parâmetro | desempenho | mais feriado certo, liberação mais certa |
| mesmo núcleo na API, na CLI e na demo | atrativa | um número só, sem divergência entre superfícies |
| adesão antecipada e limite personalizado declarado | atrativa | cobre o período de informação antes da obrigatoriedade |
| OpenAPI e ETag na API | indiferente | conveniência de integração; mantidos por custo baixo |
| auditoria sem dado pessoal | indiferente | invisível para quem calcula; justificada para investigar erro |
| promessa de liberação antes das 6h do primeiro dia útil | reversa | contraria a resolução e gera reclamação; recusada |
| persistir crédito e saldo do cliente no servidor | reversa | criaria dado pessoal sem necessidade; recusado |

## ESP-01 Produto: CD3 (custo de atraso dividido pela duração)

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto (unidade relativa de 1 a 10), sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão, com recálculo quando escopo ou prazo mudar. Fonte: Donald G. Reinertsen, The Principles of Product Development Flow, 2009.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| aviso de frescor vencido antes de 01/03/2027 | 10 | 1 | 10,00 |
| exemplo guiado de feriado na segunda empurrando a liberação | 9 | 1 | 9,00 |
| revisão da regra a cada ato novo do Banco Central | 10 | 2 | 5,00 |
| simulação de pagamento agendado consumindo o teto | 7 | 2 | 3,50 |
| calendário de feriados locais por município declarado | 6 | 3 | 2,00 |

## ESP-01 Produto: pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas, escritas antes da discussão, agrupadas e convertidas em mitigação, sinal de alerta precoce ou decisão registrada com dono. Fonte: Gary Klein, Performing a Project Premortem, Harvard Business Review, setembro de 2007.

- Causa: cliente é informado de liberação errada no feriado da segunda. Resposta: mitigação: feriado calculado e liberação no primeiro dia útil seguinte às 6h; dono: mantenedor.
- Causa: regra muda antes de 01/03/2027 e o cálculo fica velho. Resposta: sinal precoce: frescor que falha alto ao vencer; decisão: revisar a cada ato novo; dono: mantenedor.
- Causa: limite personalizado é lido como teto oficial da resolução. Resposta: mitigação: limite declarado e rotulado na resposta; dono: mantenedor.
- Causa: pagamento agendado é esquecido e o disponível sai maior que o real. Resposta: mitigação: pagamentos comandados entram na conta e são nomeados; dono: mantenedor.
- Causa: adesão antecipada é confundida com obrigatoriedade já vigente. Resposta: mitigação: período de informação e data de obrigatoriedade declarados; dono: mantenedor.

## ESP-01 Produto: mapeamento de suposições

Cada crença classificada em desejabilidade, viabilidade ou factibilidade e posicionada por importância e por evidência observável. Opinião sem observação conta como ausência de evidência. O quadrante importante e sem evidência é testado primeiro, e a decisão de perseverar, pivotar ou encerrar fica registrada com o resultado do teste quando ele rodar. Fonte: David J. Bland e Alexander Osterwalder, Testing Business Ideas, Strategyzer.

| Suposição | Tipo | Importância | Evidência observável | Teste | Decisão registrada |
|---|---|---|---|---|---|
| fintech e sistema de caixa querem responder quanto dá para usar e quando libera | desejabilidade | alta | sem evidência observável | teste do quadrante importante sem evidência: explicar o exemplo de sexta 21h até segunda 6h | perseverar se citar a janela fundida; pivotar a explicação se não citar |
| regra da Resolução BCB nº 639 permanece confirmável até a obrigatoriedade | factibilidade | alta | parcial, fonte e data de conferência na resposta | revisar a cada ato novo do Banco Central | perseverar com frescor que falha alto |
| API gratuita sustenta manutenção sem receita | viabilidade | média | sem evidência observável | medir esforço de revisão por ato novo | perseverar enquanto couber em uma passada |
| explicação junto ao número reduz reclamação de saldo travado | desejabilidade | alta | sem evidência observável | teste de explicação da liberação com o exemplo guiado | pivotar o texto se a janela não for entendida |

## ESP-01 Produto: mapa de impacto

Objetivo mensurável: todo cálculo com janela fundida, teto por tipo de conta, liberação explicada e frescor válido, igual na API, na CLI e na demo, conferido na suíte. Sem entrega órfã de objetivo, ator e impacto. Replanejamento registrado quando o impacto for atingido ou a entrega não mover o comportamento. Fonte: Gojko Adzic, Impact Mapping, gojko.net.

| Ator | Impacto (mudança de comportamento observável) | Entregável | Suposição testável |
|---|---|---|---|
| cliente que recebeu Pix fora do expediente | entende quanto dá para usar agora e quando o resto libera | resposta com disponível, retido, janela e liberação | suposição testável: ele explica a liberação de segunda às 6h |
| desenvolvedor de fintech ou caixa | usa um núcleo só em vez de reescrever a regra por tela | API, CLI e demo com o mesmo cálculo | suposição testável: as três superfícies devolvem o mesmo número |
| mantenedor | revisa a regra quando o Banco Central publica ato novo | fonte, data e frescor que falha alto | suposição testável: frescor vencido reprova a resposta |
| instituição que informa o cliente | explica adesão antecipada sem antecipar a obrigatoriedade | adesão antecipada declarada com datas | suposição testável: o período de informação aparece rotulado |
