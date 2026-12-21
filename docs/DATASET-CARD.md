# Cartão dos dados

Arquivo: `data/regra-639.json`. Natureza: regra publicada com vigência
futura escalonada; cálculo antes da vigência é simulação declarada.
Fonte primária: Banco Central do Brasil, Resolução BCB nº 639, de
18/12/2026, conferida em 21/12/2026. Calendário: feriados nacionais por
lei e expediente bancário da Febraban, conferidos na mesma data; os
feriados são calculados por regra no código, não copiados em tabela.
Frescor: 30 dias, com script que falha ao vencer. Limite conhecido:
feriado estadual ou municipal não vem embutido e entra por parâmetro;
limite personalizado é declarado por quem chama, porque a decisão é da
instituição com diligência.
