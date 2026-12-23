# Runbook

Subir: `limite-pix-api servir` ou `docker compose up --build`. Saúde:
`GET /health`. Configuração por ambiente em `.env.example`.

Frescor vencido no CI: reconferir a Resolução BCB nº 639 e o calendário,
atualizar `data/regra-639.json` e `data/frescor.json` com a nova data de
conferência, rodar a verificação completa e publicar. Nunca só esticar a
validade sem reconferir a fonte.

Erro de cálculo relatado: reproduzir com o caso da issue em teste antes
de corrigir; correção entra com teste que falhava.

## Rollback da regra e do serviço

Sem banco e sem migração: voltar é publicar a tag anterior, e o dado
da regra volta junto porque mora em `data/regra-639.json`. O
procedimento é exercitado pelo drill em `scripts/drill_rollback.py`,
que publica o artefato, injeta versão defeituosa, confirma a detecção
pelo `GET /health`, executa o retorno e mede o RTO no CI de cada push.
Depois do retorno, conferir `GET /health`, rodar a verificação
completa e registrar causa e correção no CHANGELOG antes de republicar
o cálculo corrigido com a Resolução BCB nº 639 reconferida na fonte.

## Escalação e papéis

Quem mantém é o dono do repositório. Erro de cálculo vai para issue
com o caso completo, valor, horário e calendário usados; falha de
segurança segue o canal privado do SECURITY.md, nunca issue pública.
Incidente relevante fechado ganha postmortem com dono e prazo.

## Verificação pós-retorno

Com o serviço de volta, repetir o caso da issue que motivou o retorno
contra `GET /health` e contra o cálculo do limite noturno, conferindo
valor liberado e valor retido até as 6h do primeiro dia útil seguinte.
Só republicar a correção quando esse caso passar em teste e o frescor
de `data/frescor.json` estiver dentro da validade.
