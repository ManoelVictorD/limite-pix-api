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

## ESP-01 Produto: teste de porta falsa e sensibilidade de preço de Van Westendorp (passada de 28/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem exposição feita, sem amostra coletada e sem demanda, clique ou preço afirmado como fato. As duas práticas desta passada completam as nove do catálogo ESP-01 neste repo.

### Teste de porta falsa

Candidata ainda sem demanda provada: aviso de liberação do excedente retido, com a hora das 6h do primeiro dia útil seguinte calculada para a janela do recebimento. Ponto de entrada real na demonstração, junto ao talão de conferência com disponível agora, retido e liberação, sugerindo disponibilidade sem cobrar por algo inexistente. Fonte: Testing Business Ideas, seção 2.5 Fake Door.

- Hipótese declarada antes da exposição: quem recebe Pix à noite, no fim de semana ou em feriado quer ser avisado quando o excedente acima do teto liberar, em vez de conferir o saldo travado.
- Limiar de decisão definido antes da exposição: construir só se, na janela registrada, os pedidos de aviso superarem os cliques sem pedido e houver pedidos dos dois tipos de conta, pessoa natural e pessoa jurídica; expostos, cliques e pedidos anotados antes de decidir.
- Clique leva a aviso honesto de que ainda não existe, com pedido de aviso opcional, sem cobrança e sem coleta além do pedido.
- Registro do resultado: hipótese, limiar, expostos, cliques e pedidos anotados nesta seção ao fim da janela; sem exposição feita até 28/12/2026, nenhum número é afirmado e a decisão fica pendente da janela.
- Retirada do artefato: a porta sai do ar ao fim da janela do teste, construída ou não a candidata, sem manter promessa no lugar onde a necessidade aparece.

### Sensibilidade de preço de Van Westendorp

Decisão de preço ainda sem faixa provada. Conceito precificado declarado antes da coleta: acesso hospedado à API do teto do Pix fora do expediente, com janela colada, feriado e liberação calculados com fonte e frescor. Unidade de cobrança declarada: reais por mês, por mil cálculos. Perfil e tamanho da amostra: fintech, conta digital, e-commerce e sistema de caixa que hoje escreve a regra do teto à mão em cada tela; amostra alvo declarada como estimativa de coleta: 25 respondentes desse perfil, sem amostra coletada até 28/12/2026. Fonte: CRAN, pacote pricesensitivitymeter, Van Westendorp Price Sensitivity Meter Analysis.

Quatro perguntas abertas, nesta ordem, sem valor sugerido na pergunta:
1. Barato demais a ponto de duvidar da qualidade: abaixo de que valor mensal por mil cálculos você duvidaria que janela colada, feriado e teto por tipo de conta estão certos?
2. Barato: a partir de que valor a API pareceria barata diante de mostrar saldo travado sem explicar a liberação ao cliente?
3. Caro: a partir de que valor ela começaria a parecer cara, mas ainda cogitável antes de o teto virar obrigatório em março de 2027?
4. Caro demais para considerar: acima de que valor você nem cogitaria assinar e manteria a regra escrita à mão em cada tela?

- Respostas fora da ordem crescente entre as quatro perguntas são contadas como inválidas, registradas com a contagem e excluídas das curvas por critério declarado antes da coleta, sem correção silenciosa do valor respondido.
- Leitura: curvas acumuladas das quatro respostas sobre a mesma escala de preço; faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal; ponto de indiferença e ponto ótimo lidos só como referência de percepção, nunca como demanda provada.
- Decisão final cruzada com custo de manter o conceito, margem necessária e teste real de compra antes de qualquer preço virar oferta; percepção de preço sozinha não autoriza cobrar.
- Registro do resultado: conceito, unidade, perfil, tamanho da amostra, respostas inválidas, curvas, os quatro pontos e a decisão tomada anotados nesta seção quando a coleta rodar; sem coleta feita até 28/12/2026, nenhuma faixa é afirmada.

## ESP-01 Produto: análise conjunta de escolha (passada de 30/12/2026)

Decisão que a análise precisa sustentar: escolher o pacote da API do teto de uso do Pix recebido fora do horário comercial, para quem precisa explicar saldo retido e hora de liberação. Registro sem número inventado: atributo e nível abaixo são do produto real já descrito neste documento, hipótese aparece como hipótese e nenhum respondente, escolha, demanda ou preço é afirmado como fato. Fonte: Stanford Graduate School of Business, Conjoint Analysis in Marketing Research: A Review of New Developments, Working Paper 1070.

Atributos poucos e independentes, com níveis realistas e concretos:
- cálculo entregue: disponível agora, retido e liberação; os três mais janela fundida com feriados nacionais e bancários; os três mais feriado local por parâmetro e limite personalizado declarado.
- integração: API local com OpenAPI; API mais CLI e demonstração com o mesmo núcleo; os dois mais eventos de liberação assinados para o sistema do cliente.
- confiança: fonte e data da regra em cada resultado; fonte mais auditoria sem dado pessoal; os dois mais simulação de pagamento antes de valer para o cliente.
- preço: três níveis em reais por mês por mil cálculos, fixados antes da coleta a partir da faixa de percepção quando ela existir, sem valor afirmado nesta seção.

Combinações impossíveis ou proibidas declaradas antes da coleta: perfil que trate saldo anterior como consumo do teto é proibido, assim como nível que separe janela colada ou guarde dado pessoal do recebedor. Perfil combinado fora dessas proibições é montado só com os níveis acima, sem nível novo criado na hora da tarefa.

Tarefa de escolha repetida: em cada tarefa, escolher entre três perfis completos da API ou nenhum deles, imaginando responder ao cliente quanto do Pix da noite dá para usar e quando o resto libera. A opção de nenhum fica sempre visível, porque recusar todos os perfis é resposta real e não erro de coleta. A ordem dos perfis e das tarefas varia entre respondentes para a posição não virar atributo escondido.

- Hipótese declarada antes da coleta: quem recebe Pix fora do horário troca integração ampla por cálculo igual na API, na CLI e na demonstração, com feriado local e auditoria sem dado pessoal.
- Perfil e tamanho da amostra: desenvolvedor de fintech, conta digital, comércio eletrônico e sistema de caixa que recebe Pix fora do horário comercial; amostra alvo declarada como estimativa de coleta: 25 respondentes desse perfil, sem coleta até 30/12/2026.
- Leitura só após a coleta: utilidades parciais estimadas por nível e importância relativa de cada atributo lida pela amplitude entre seus níveis, com a contagem de escolhas de nenhum relatada junto, sem transformar preferência declarada em demanda provada.
- Simulação de preferência só dentro dos níveis testados, nunca extrapolada para nível, preço ou combinação fora da tarefa, e nunca lida como receita ou venda provada.
- Decisão final cruzada com o custo de entregar cada nível escolhido e com teste real de compra ou uso antes de qualquer perfil virar oferta, plano ou preço público.
- Registro do resultado: NÃO executado e sem coleta até 30/12/2026. Quando rodar, atributos, níveis, proibições, tarefas, perfil, tamanho da amostra, utilidades parciais, importâncias relativas, simulações dentro dos níveis testados e decisão tomada serão anotados nesta seção; até lá nenhuma utilidade, importância ou preferência é afirmada.

## ESP-01 Produto: priorização MoSCoW por prazo fixo (passada de 31/12/2026)

Prazo que manda nesta classificação: o marco fechado já citado neste documento é a obrigatoriedade do teto em 01/03/2027, com adesão antecipada antes dela, janela em que quem recebe Pix fora do horário comercial precisa explicar saldo retido e hora de liberação sem errar a janela. A data é o marco declarado do produto, não promessa a cliente nomeado, e nenhum requisito abaixo inventa usuário, demanda, métrica ou preço. Fonte: Agile Business Consortium, What is MoSCoW Prioritization.

Must Have, só o que sem ele a entrega perde o sentido ou fica ilegal, insegura ou inviável, somando no máximo sessenta por cento do esforço da janela:
- cálculo de disponível agora, retido e liberação pela Resolução BCB nº 639, igual na API, na CLI e na demonstração, porque número diferente por canal destrói a explicação ao cliente e o sentido do núcleo único.
- janela fundida de sexta à noite até segunda de manhã, com feriado empurrando a liberação, porque separar janela colada libera saldo antes da hora e quebra a regra.
- saldo anterior nunca contado como consumo do teto, e nenhum dado pessoal persistido, porque contar saldo velho retém dinheiro indevidamente; guardar dado pessoal cria risco sem função.

Should Have, importante e esperado, mas a entrega ainda se sustenta sem ele se a janela apertar:
- feriado local por parâmetro e limite personalizado declarado no cálculo, porque ajusta o cálculo à praça e ao cliente, sem bloquear o teto padrão.
- fonte, data de conferência e frescor da regra em cada resultado, porque prova de onde veio o número, embora o cálculo já esteja certo.

Could Have, desejável e primeiro a sair, reservado em torno de vinte por cento do esforço como contingência da janela:
- eventos de liberação assinados para o sistema do cliente, porque avisa a liberação sem consulta repetida, entra se sobrar janela.
- simulação de pagamento antes de valer para o cliente, porque ajuda a testar cenário, dispensável para o cálculo vigente.

Won't Have this time, fora desta entrega com exclusão registrada para não voltar de forma informal:
- execução ou agendamento do Pix pelo produto: exclusão registrada: calcular teto não é movimentar dinheiro, e misturar os dois muda o risco.
- consulta de saldo real em instituição financeira: exclusão registrada: saldo real pede integração bancária fora desta entrega.

Na corrida até 01/03/2027, eventos assinados e simulação cedem antes de janela fundida e núcleo único: escopo encolhe, a obrigatoriedade não se move. Troca de categoria só com registro aqui, datado e justificado.

## ESP-01 Produto: pontuação RICE e OKR (passada de 01/01/2027)

Pontuação RICE das iniciativas reais deste produto, na fórmula Reach vezes Impact vezes Confidence dividido por Effort. Reach é alcance estimado por trimestre, Impact segue a escala de 0,25 a 3, Confidence é percentual de confiança na estimativa e Effort é semanas-pessoa. Todos os números são estimativa de planejamento declarada para ordenar o trabalho, nunca métrica de usuário coletada, porque nenhuma telemetria de uso existe hoje neste produto. Fonte do método: Intercom, RICE scoring model.

| Iniciativa | Reach | Impact | Confidence | Effort | RICE | Leitura |
|---|---|---|---|---|---|---|
| exemplos de integração por linguagem para quem chama a API | 700 | 1 | 90% | 1 | 630 | exemplo pronto encurta a integração de fintech e de sistema de caixa |
| simulação de pagamento antes de valer para o cliente | 650 | 2 | 90% | 2 | 585 | testar cenário antes da obrigatoriedade evita surpresa em março de 2027 |
| eventos de liberação assinados para o sistema do cliente | 500 | 3 | 80% | 3 | 400 | avisar a liberação sem consulta repetida muda a experiência de quem espera o saldo |
| resposta de erro com a janela calculada para depuração | 380 | 1 | 90% | 1 | 342 | erro que mostra a janela acelera o suporte de quem integrou |
| feriado local por parâmetro com calendário municipal curado | 420 | 2 | 60% | 3 | 168 | feriado da praça empurra liberação e hoje depende de quem chama declarar |

Ordenação resultante: 1º exemplos de integração por linguagem para quem chama a API (630); 2º simulação de pagamento antes de valer para o cliente (585); 3º eventos de liberação assinados para o sistema do cliente (400); 4º resposta de erro com a janela calculada para depuração (342); 5º feriado local por parâmetro com calendário municipal curado (168). Limiar de corte deste ciclo: RICE de pelo menos 371; acima dele a iniciativa entra na fila do ciclo, abaixo espera a próxima rodada de pontuação, sem entrar por entusiasmo informal. Recalcular qualquer número pede registro nesta seção com motivo, para a ordenação não mudar em silêncio.

OKR do ciclo. Objetivo: Quem recebe Pix fora do horário comercial explicando saldo retido e hora de liberação com o mesmo número na API, na CLI e na demonstração.
Resultados-chave: (1) linha de base hoje, cálculo por janela fundida com feriados e limite personalizado entregue, sem eventos de liberação assinados; meta, eventos assinados entregues ou registrados como fora do ciclo com a razão escrita, antes da obrigatoriedade de 01/03/2027. (2) linha de base hoje, nenhuma contagem publicada de casos de janela conferidos; meta, contagem publicada cobrindo sexta à noite até segunda de manhã, feriado empurrando liberação e saldo anterior fora do consumo do teto, 100% iguais nos três canais. (3) linha de base hoje, zero iniciativas acima do corte RICE entregues; meta, as duas primeiras da ordenação entregues com CI verde e nenhum dado pessoal persistido.
Sem telemetria de chamadas hoje, o OKR mede cálculo provado e igualdade entre canais, nunca volume de Pix inventado.
