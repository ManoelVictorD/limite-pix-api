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
