# Privacidade

A limite-pix-api não coleta, não persiste e não transmite dado pessoal.
O cálculo roda sobre os lançamentos informados na requisição e a resposta
volta para quem chamou. A auditoria registra só rota, método, status,
duração e identificador da requisição, sem corpo e sem valor monetário.
A demo calcula no navegador e não envia nada para servidor.



## Encarregado pelo tratamento, artigo 41 da LGPD, registro de 2026-12-28

O fluxo real desta API é cálculo sobre valores e horários informados na requisição: tipo de conta, saldo anterior, créditos e pagamentos entram, o resultado sai na resposta, e nada é persistido. A auditoria registra só rota, método, status, duração e identificador da requisição, sem corpo e sem valor monetário. Não há campo para nome, CPF ou chave Pix.

Encarregado indicado para este repositório: o mantenedor do projeto, conta ManoelVictorD no GitHub, no papel de canal de comunicação com titulares e com a ANPD para este produto. Canal real já existente: issue do repositório com o caso concreto e sem dado pessoal, conforme o SUPPORT.md. Vulnerabilidade segue o canal privado do SECURITY.md.

Quem hospeda a API e decide registrar dado pessoal no próprio ambiente responde por esse registro; este código não cria essa cópia.
