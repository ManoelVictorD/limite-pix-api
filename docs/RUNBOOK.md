# Operação da limite-pix-api

Esta API calcula, pela Resolução BCB nº 639, quanto de um Pix recebido
à noite, no fim de semana ou em feriado pode ser usado de imediato,
quanto fica retido pelo teto acumulado e quando o excedente libera,
às 6h do primeiro dia útil seguinte. Errar aqui é prometer dinheiro
que o cliente ainda não pode movimentar.

## Subida do serviço

Suba com `limite-pix-api servir` ou `docker compose up --build`, com o
ambiente descrito em `.env.example`. A regra do teto, valores por tipo
de conta e calendário, mora em `data/regra-639.json`. Antes de
publicar, rode a verificação completa e confira um caso noturno de
pessoa natural e um de pessoa jurídica contra os tetos da resolução.

## Saúde e frescor da resolução

`GET /health` respondendo é o sinal mínimo; o que protege o cálculo é
`data/frescor.json` dentro da validade. Frescor vencido no CI pede
reconferência da Resolução BCB nº 639 e do calendário de feriados,
atualização de `data/regra-639.json` com a nova data de conferência e
publicação só depois disso. Nunca estique a validade sem reler a fonte,
porque teto e calendário mudam por norma, não por vontade do repo.

## Diagnóstico de cálculo contestado

Valor liberado ou retido contestado se reproduz com o caso completo da
issue, tipo de conta, saldo anterior, créditos com horário e pagamentos
já comandados, em teste que falha antes de qualquer correção. Confira
primeiro a janela: período noturno das 20h às 6h, fim de semana e
feriado têm tratamento próprio, e a fase de adesão facultativa de
janeiro e fevereiro de 2027 não é a obrigatoriedade de março.

## Rollback da regra

Sem banco e sem migração, voltar é publicar a tag anterior, com a regra
junto, pois ela está versionada em `data/regra-639.json`. O retorno é
exercitado pelo drill de `scripts/drill_rollback.py` em cada push: ele
publica o artefato, injeta versão defeituosa, confirma a detecção pelo
`GET /health`, executa a volta e mede o RTO. Com o serviço de volta,
repita o caso que motivou o retorno conferindo valor liberado e valor
retido até as 6h do primeiro dia útil seguinte, e só republica a
correção com esse caso verde em teste, frescor válido e causa anotada
no CHANGELOG.

## Escalação e postmortem

O mantenedor é o dono do repositório. Erro de cálculo abre issue com
valor, horário e calendário usados; falha de segurança vai pelo canal
privado do SECURITY.md, nunca em issue pública. Incidente relevante
fechado ganha postmortem com dono e prazo, contando impacto e linha do
tempo do cálculo errado sem culpar pessoa.
