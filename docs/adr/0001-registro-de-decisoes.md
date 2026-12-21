# ADR 0001: decisões de nascimento

- Dinheiro em centavos inteiros no núcleo; float nunca decide teto.
- Janelas sobrepostas fundidas numa janela contínua com um teto só,
  porque a norma define os períodos mesmo com sobreposição e o teto é
  acumulado no período de referência em avaliação.
- Liberação às 6h do primeiro dia útil seguinte ao início da janela,
  leitura da nota do Banco Central de 18/12/2026 combinada com o texto
  da resolução.
- Feriado calculado por regra, nunca tabela copiada sem fonte; feriado
  local por parâmetro declarado.
- Sem banco, sem autenticação e sem estado: o cálculo é público e a
  entrada não precisa persistir.
- Demo em HTML, CSS e JS puros com núcleo espelhado e contrato testado,
  pelo orçamento de celular registrado em docs/DESIGN.md.
