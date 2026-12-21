# Auditoria de nascimento, 21/12/2026

Verificação local antes da publicação, com números medidos:

- 48 testes passando (unidade, integração HTTP, contrato demo igual API
  igual CLI, snapshot, adversariais, dados e configuração).
- Cobertura com branch de 92 por cento, travada em fail_under 92.
- Mutação dirigida 5 de 5 mortos, break 100.
- Fuzz do parser: 6000 entradas, nenhuma exceção fora do contrato.
- Lint e formatação ruff limpos; tipos com mypy no CI.
- QA visual: console zero, axe sem violações critical ou serious,
  zero rolagem horizontal em 320, 390, 430, 768, 1024, 1280, 1440 e
  1920 px, capturas desktop, tablet e mobile olhadas e baselines
  versionadas. Defeito achado e corrigido na mesma passada: linha do
  crédito estourava o talão no desktop e o número quebrava.
- Detector de semelhança contra irmãos do lote: 0,28 contra
  abono-sem-perder, 0,21 contra folha-dois-regimes e 0,55 contra
  pauta-anpd-2027, todos abaixo de 0,70; varredura de sinais de padrão
  de IA sem reprovação no índice e no README.
- Performance: demo inteira abaixo de 10 KB gzip; núcleo p95 abaixo de
  1 ms no orçamento executável.
- Frescor dos dados válido até 20/01/2027, com script que falha ao
  vencer.
- Canário de integridade novo plantado no README e no THREAT-MODEL,
  idêntico nos dois, URL nunca acessada.
- Grep de resíduo e de travessão nos materiais: limpo.

Ressalvas honestas: a fonte primária foi conferida no texto da
Resolução BCB nº 639, de 18/12/2026, em espelho do documento oficial,
porque a busca não devolveu a URL direta do Banco Central; feriado
estadual ou municipal não vem embutido e entra por parâmetro; limite
personalizado é declarado por quem chama, porque a decisão é da
instituição.
