# Especialistas por disciplina do limite-pix-api

Vereditos de 21/12/2026, com referência, decisão e evidência por item,
amarrados à árvore do HEAD publicado. Departamento sem superfície
neste produto é N/A declarado com o motivo, nunca pulado.

- ESP-01: PASSA. Evidência: arquitetura de núcleo puro em src/limite_pix_api/core com API, CLI e demo finas por cima, docs/architecture.md.
- ESP-02: PASSA. Evidência: segurança web com erro sem eco, rate limit, cabeçalhos e innerHTML ausente, THREAT-MODEL.md.
- ESP-03: PASSA. Evidência: QA visual com screenshot desktop, tablet e mobile e baselines versionadas em tests/visual-baselines.
- ESP-04: PASSA. Evidência: acessibilidade axe sem critical ou serious, foco visível e alvo de toque de 44 px.
- ESP-05: PASSA. Evidência: performance com budget executável em scripts/perf_budget.py e demo abaixo de 10 KB gzip.
- ESP-06: PASSA. Evidência: testes de unidade, integração, contrato, fuzz de 6000 entradas e mutação dirigida 5 de 5 com break 100.
- ESP-07: PASSA. Evidência: cadeia de suprimentos com actions por SHA, actions.lock, SBOM CycloneDX, Socket e Scorecard.
- ESP-08: PASSA. Evidência: privacidade sem coleta e sem dado pessoal persistido, auditoria só com rota, status e duração, PRIVACY.md.
- ESP-09: PASSA. Evidência: conteúdo com fonte primária e data de conferência, vigência declarada antes de 01/03/2027.
- ESP-10: PASSA. Evidência: responsivo na matriz de 320, 390, 430, 768, 1024, 1280, 1440 e 1920 px sem rolagem horizontal.
- ESP-11: PASSA. Evidência: design de talão de caixa com tokens versionados e objeto assinatura, a régua da janela, docs/DESIGN.md.
- ESP-12: PASSA. Evidência: DAST ZAP baseline contra a demo publicada, com gate de alerta alto e regras justificadas em .zap/rules.tsv.
- ESP-13: PASSA. Evidência: dependências com Dependabot e cooldown de 7 dias, pip-audit e revisão de dependências bloqueantes.
- ESP-14: PASSA. Evidência: regressão visual com baselines versionadas e razão de captura conferida no QA visual.
- ESP-15: PASSA. Evidência: orçamento de celular declarado e medido, fonte do sistema e zero imagem pesada na demo.
- ESP-16: PASSA. Evidência: teclado com pular para a calculadora, foco visível, aria-busy no carregando e movimento reduzido respeitado.
- ESP-17: PASSA. Evidência: ruff e formatação que reprovam no CI, mypy nos tipos e materiais sem travessão.
- ESP-18: PASSA. Evidência: frescor de dados com validade de 30 dias que reprova e contrato de dados executável sobre os JSON.
- ESP-19: PASSA. Evidência: observabilidade com uptime horário da demo, issue de alerta e security.txt publicado.
- ESP-20: PASSA. Evidência: servidor local com health, OpenAPI, ETag e contêiner sem privilégio somente leitura, docs/RUNBOOK.md.
- ESP-21: PASSA. Evidência: documentação completa com matriz A65, catálogo A57 a A64, design, produto e dicionário de dados.
