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
