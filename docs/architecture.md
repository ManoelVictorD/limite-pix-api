# Arquitetura

Três camadas, dependência só para dentro:

- `core/calendario.py`: feriados por regra (fixos e móveis pela Páscoa),
  dia útil, janelas de referência fundidas e liberação.
- `core/calculo.py`: dinheiro em centavos inteiros, agrupamento por
  janela, teto, retido, disponível, vigência e simulação de pagamento.
  Sem HTTP, sem relógio escondido: a referência entra como parâmetro.
- `core/dados.py`: carga e validação da regra com fonte e do frescor.
- `app.py`: FastAPI fina sobre o núcleo, com rate limit, teto de corpo,
  erro sem eco, ETag e auditoria sem dado pessoal.
- `cli.py` e `demo/app.js`: mesmo cálculo, contrato testado entre os
  três. A demo espelha o núcleo em JavaScript puro e o teste de contrato
  compara o resultado com o Python no mesmo caso.

Sem banco e sem estado: escalar é subir mais processo atrás de gateway.
