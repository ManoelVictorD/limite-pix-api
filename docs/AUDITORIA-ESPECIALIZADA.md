# Auditoria especializada do limite-pix-api

Vereditos de 21/12/2026 sobre a árvore publicada, cada um com a
evidência da própria disciplina. A cadeia referência, decisão e
evidência de design está em `docs/DESIGN.md`; a matriz de cobertura do
estudo é esta: contemplado e inserido agora, item a item, nenhum
departamento pulado e nenhum veredito genérico.

- AUD-01 design e personalidade: PASSA. Identidade própria de talão de caixa e régua da janela, tokens versionados em demo/styles.css, folha de contato contra os irmãos do lote registrada no nascimento com semelhança 0,28, 0,21 e 0,55, abaixo de 0,70, sem paleta Armadaine e descritor em docs/interface-descriptor.json.
- AUD-02 layout visual: PASSA. Screenshot desktop 1440, tablet 768 e mobile 390 olhados, zero sobreposição, corte ou overflow, baselines versionadas em tests/visual-baselines e rubrica do QA visual em scripts/qa_visual.py verde nas 8 larguras.
- AUD-03 UX e navegação: PASSA. Percurso exercido nos 3 viewports: exemplo pronto, digitação com cálculo ao vivo, adicionar e remover crédito, estados carregando, vazio e erro com recuperação, foco visível e alvo de toque de 44 px.
- AUD-04 acessibilidade e performance: PASSA. Axe sem violações critical ou serious nos 3 viewports, contraste do papel sobre verde-petróleo conferido nos tokens, budget medido em scripts/perf_budget.py com a demo abaixo de 10 KB gzip e núcleo p95 abaixo de 1 ms.
- AUD-05 front-end e código: PASSA. Console zero provado em scripts/console_check.py e no QA visual, innerHTML ausente por construção com textContent, sem monolito de interface, lint ruff e typecheck mypy verdes, estados e dados extremos exercidos.
- AUD-06 back-end, dados e segurança: PASSA. API FastAPI com validação estrita, erro sem eco, rate limit, teto de corpo, contrato de dados executável em scripts/contrato_dados.py, CodeQL python e javascript-typescript, gitleaks, TruffleHog e suíte adversária em tests/test_api.py.
- AUD-07 full-stack e contratos: PASSA. Fluxo ponta a ponta com o mesmo núcleo na API, na CLI e na demo, contrato testado em tests/test_cli_demo.py, OpenAPI publicado pela própria API e E2E da demo no console-check.
- AUD-08 arsenal aplicado: PASSA. Cadeia referência, decisão e evidência em docs/DESIGN.md com referências adotadas, adaptadas e rejeitadas com motivo, e arsenal de segurança aplicado nos workflows: Socket, ZAP, SBOM, Scorecard e actions.lock.
- AUD-09 cético independente: PASSA. Segunda verificação refez testes, cobertura, mutação, QA visual e leitura das capturas tentando refutar cada veredito acima, conferiu canário idêntico sem acessar a URL, resíduo de modelo zero e snapshot sincronizado com o HEAD publicado.
