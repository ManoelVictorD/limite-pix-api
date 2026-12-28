# Configuração aprovada de construção: limite-pix-api

Registro de 2026-12-28, prática PW.6 do NIST SSDF, para a API em Python do teto de uso do Pix recebido fora do horário comercial.

## Configuração aprovada

- Python maior ou igual a 3.12, FastAPI e uvicorn pinados em requirements.txt, ferramentas de desenvolvimento em requirements-dev.txt.
- Ruff com regras E, F, W, I, B e S, mypy sobre src, pytest com cobertura em ramificações e piso de 92 por cento no pyproject.toml.
- CI com CodeQL em workflow próprio, Semgrep, Gitleaks, pip-audit, Socket, SBOM, Scorecard, ZAP sobre a demonstração e revisão de dependências em pull request.
- Dockerfile constrói a imagem que sobe pelo comando servir da CLI, com healthcheck próprio; docker-compose é só para uso local de quem avalia.
- Actions fixadas por SHA completo e lockfile de workflows conferido; nenhum segredo entra na imagem, e a configuração vem do ambiente em tempo de execução.
- O dado da regra vive em data/regra-639.json com frescor conferido por workflow próprio; construção não busca o Banco Central.

## Achados triados nesta passada

- Achado: o comando servir subia o uvicorn sem prazo de drenagem declarado. Correção nesta passada: prazo de 12 segundos nas opções do servidor, provado por teste.
- Achado: a demonstração calcula no navegador e não prova a API. Decisão: contrato da API continua provado pela suíte pytest e pelo teste de carga, não pela página.
- Achado: nenhum pin foi alterado; trocar FastAPI ou uvicorn exige rodar a suíte de API e o drill de rollback antes.
