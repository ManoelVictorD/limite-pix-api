# Matriz de testes

| Camada | Cobertura | Comando |
| --- | --- | --- |
| Unidade | calendário, Páscoa, janelas fundidas, liberação, teto, vigência | pytest tests/test_calendario.py tests/test_calculo.py |
| Integração | HTTP, ETag, erro sem eco, rate limit, OpenAPI | pytest tests/test_api.py |
| Contrato | demo igual API igual CLI no mesmo caso, snapshot | pytest tests/test_cli_demo.py |
| Dados e configuração | fonte, frescor, ambiente, resíduo e travessão | pytest tests/test_dados_config.py |
| Cobertura | branch, fail_under medido no pyproject | coverage run e report |
| Mutação | mutantes dirigidos com break | scripts/mutation_check.py |
| Fuzz | parser de entrada com lixo gerado | fuzz/fuzz_target.py |
| Visual e acessibilidade | axe, console zero, overflow em 8 larguras, capturas | scripts/qa_visual.py |
| Performance | orçamento da demo e p95 do núcleo; carga k6 opcional | scripts/perf_budget.py, tests/carga.k6.js |
| Segurança | CodeQL, gitleaks, pip-audit, revisão de dependências, Scorecard | workflows |
| Frescor | validade dos dados da regra | scripts/frescor_check.py |

Não aplicável por superfície inexistente: banco de dados, autenticação,
fila, hardware e firmware. Nada disso existe neste projeto.
