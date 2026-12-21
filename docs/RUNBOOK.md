# Runbook

Subir: `limite-pix-api servir` ou `docker compose up --build`. Saúde:
`GET /health`. Configuração por ambiente em `.env.example`.

Frescor vencido no CI: reconferir a Resolução BCB nº 639 e o calendário,
atualizar `data/regra-639.json` e `data/frescor.json` com a nova data de
conferência, rodar a verificação completa e publicar. Nunca só esticar a
validade sem reconferir a fonte.

Erro de cálculo relatado: reproduzir com o caso da issue em teste antes
de corrigir; correção entra com teste que falhava.
