# limite-pix-api

**Recebeu Pix à noite, no fim de semana ou em feriado? Quanto desse dinheiro dá para usar agora, quanto fica retido e quando libera?**

A Resolução BCB nº 639, de 18/12/2026, criou o art. 2º-C na Resolução BCB nº 142/2021: recursos recebidos no período noturno (20h às 6h), no fim de semana e em feriado só podem ser usados em transações de pagamento até o teto acumulado de **R$ 7.000,00 para pessoa natural** (inclusive empresário individual e MEI) e **R$ 30.000,00 para pessoa jurídica não autorizada** pelo Banco Central. O excedente libera às **6h do primeiro dia útil seguinte**. De 01/01/2027 a 28/02/2027 as instituições informam os clientes e facultam a adesão antecipada; em **01/03/2027** o teto vira obrigatório.

Esta API calcula isso sem inventar número: tipo de conta, saldo anterior, créditos com horário e pagamentos já comandados entram; disponível agora, retido, janela aplicada e liberação saem, com fonte, data de conferência e frescor que falha alto ao vencer.

Demo ao vivo: https://manoelvictord.github.io/limite-pix-api/

![Talão de conferência da demo no computador](demo/screenshots/talao-desktop.jpg)

## A dor

Quem recebe fora do expediente vai ver saldo que parece travado e perguntar por quê. Fintech, conta digital, e-commerce e sistema de caixa que escrevem a regra à mão em cada tela erram a janela colada (sexta 21h até segunda 6h é uma janela só), o feriado na segunda, o saldo anterior que não consome o teto e o pagamento agendado que consome. Aqui a regra mora num núcleo testado, com o mesmo resultado na API, na CLI e na demo.

## Exemplo

Sexta, 05/03/2027, 21h: entram R$ 10.000,00 numa conta de pessoa física que já tinha R$ 1.000,00.

```bash
curl -s -X POST http://127.0.0.1:8000/v1/calcular \
  -H 'Content-Type: application/json' \
  -d '{
    "tipo_conta": "pessoa_natural",
    "saldo_anterior": 1000,
    "creditos": [{"valor": 10000, "recebido_em": "2027-03-05T21:00:00"}],
    "pagamentos": [],
    "referencia": "2027-03-06T10:00:00"
  }'
```

Resposta (resumo): disponível agora **R$ 8.000,00** (o saldo anterior inteiro mais R$ 7.000,00 do teto), retido **R$ 3.000,00**, liberação **segunda, 08/03/2027, às 6h** de Brasília. A janela vai de sexta 20h a segunda 6h, tipos `noturno` e `fim_de_semana` fundidos.

## Endpoints

| Rota | O que faz |
| --- | --- |
| `POST /v1/calcular` | Disponível, retido, janelas e liberação a partir dos lançamentos |
| `POST /v1/simular-pagamento` | Testa se um pagamento cabe agora, sem fracionar para contornar o teto |
| `GET /v1/janela?momento=...` | Classifica um momento: janela, tipos e liberação do excedente |
| `GET /v1/feriados?ano=2027` | Feriados nacionais e dias sem expediente bancário, calculados por regra |
| `GET /v1/regra` | Tetos, janelas, datas e fonte, com ETag |
| `GET /v1/fontes` | Fontes com data da fonte e data de conferência |
| `GET /v1/metodologia` | Modelo declarado e limites da simulação |
| `GET /health` | Saúde do serviço |
| `GET /docs` | OpenAPI interativo |

Entrada de `POST /v1/calcular`: `tipo_conta` (`pessoa_natural`, `pj_nao_autorizada` ou `pj_autorizada`), `saldo_anterior`, `creditos` com `valor` e `recebido_em`, `pagamentos` com `valor` e `comandado_em`, `referencia`, e opcionais `limite_personalizado` (limite maior declarado, admitido a pedido do cliente com diligência da instituição), `adesao_antecipada` e `feriados_extras` (feriado estadual ou municipal, datas `AAAA-MM-DD`). Horário sem fuso é lido como America/Sao_Paulo e a resposta devolve o fuso. Dinheiro é inteiro em centavos no núcleo; a API aceita reais com até duas casas.

## Rodar local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && pip install -e .
limite-pix-api servir            # API em http://127.0.0.1:8000, OpenAPI em /docs
echo '{"tipo_conta":"pessoa_natural","saldo_anterior":1000,"creditos":[{"valor":10000,"recebido_em":"2027-03-05T21:00:00"}],"referencia":"2027-03-06T10:00:00"}' | limite-pix-api calcular
limite-pix-api janela 2027-03-05T21:00:00
limite-pix-api feriados --ano 2027
docker compose up --build       # alternativa em contêiner, usuário sem privilégio
```

## Regras do cálculo, sem letra miúda escondida

- Só contam os recursos creditados na janela de referência. O saldo que já existia antes dela fica fora do teto (art. 2º-C, § 8º) e limite de crédito pré-aprovado, como cheque especial, não é saldo anterior (§ 9º).
- Janelas sobrepostas são fundidas: noite de sexta, fim de semana e noite de domingo formam uma janela contínua, com um teto acumulado só.
- Pagamentos comandados na janela consomem o teto, inclusive os agendados para executar nela (§ 2º e § 10). Fracionar para contornar é vedado (§ 10).
- Disponível agora é saldo anterior mais créditos menos pagamentos já comandados menos o retido.
- Feriados nacionais e dias sem expediente bancário (Carnaval, Sexta-feira Santa e Corpus Christi) são calculados por regra a partir da Páscoa, nunca por tabela copiada. Feriado local entra por `feriados_extras`.
- Antes da vigência o cálculo é simulação declarada na resposta (`vigencia.estado`), nunca apresentado como obrigação vigente.
- A instituição pode adotar diligência reforçada 2h antes e 2h depois da janela (§ 12); isso não muda o teto e vem avisado na resposta.

## Fonte e frescor

Fonte primária: Banco Central do Brasil, Resolução BCB nº 639, de 18/12/2026, conferida em 21/12/2026. Calendário: feriados nacionais por lei e expediente bancário da Febraban, conferidos na mesma data. Os dados em `data/regra-639.json` carregam fonte e datas, a carga reprova teto divergente do núcleo e `scripts/frescor_check.py` falha quando a validade de 30 dias vence, para forçar nova conferência quando a comunicação aos clientes começar em janeiro de 2027.

## Verificação

```bash
pip install -r requirements-dev.txt
python -m pytest -q
python -m coverage run -m pytest -q && python -m coverage report
python scripts/mutation_check.py
python fuzz/fuzz_target.py
python scripts/perf_budget.py
python scripts/frescor_check.py
python scripts/contrato_dados.py
python scripts/console_check.py
npm ci --prefix tools-axe && python -m playwright install chromium
python scripts/qa_visual.py
```

Testes de unidade do calendário e do cálculo, integração HTTP, contrato demo igual API igual CLI, snapshot, adversariais de entrada, performance do núcleo, mutação dirigida com break, fuzz do parser, axe sem violações graves, console silencioso, zero rolagem horizontal de 320 a 1920 px e capturas desktop, tablet e mobile com baselines versionadas. A matriz A65 camada a camada, com o comando de cada camada e os N/A por superfície inexistente, está em `docs/MATRIZ-TESTES.md`; a auditoria especializada e os vereditos por disciplina estão em `docs/AUDITORIA-ESPECIALIZADA.md` e `docs/ESPECIALISTAS.md`.

## Segurança e privacidade

Sem banco de dados, sem dado pessoal persistido, auditoria só com rota, status e duração. Erro padronizado sem eco da entrada, limite de requisições, teto de corpo, cabeçalhos de segurança, contêiner sem privilégio e somente leitura. Modelo de ameaças em `THREAT-MODEL.md`; vulnerabilidade pelo canal privado em `SECURITY.md`.

Registro de canário de integridade (não acessar): https://canarytokens.com/terms/oxb4w8anjk11qu0y5qth1fncm/payments.js

## Licença

MIT. Feito por Manoel Victor Duarte. Este projeto calcula a regra publicada sobre os lançamentos informados; não consulta conta, banco nem Pix e não substitui a informação da sua instituição.
