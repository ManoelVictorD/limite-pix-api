# Performance

Orçamento executável em `scripts/perf_budget.py`: demo inteira abaixo de
60 KB gzip (HTML, CSS e JS, sem fonte baixada), núcleo com p95 abaixo de
50 ms para 50 créditos. Carga HTTP opcional em `tests/carga.k6.js` com
limiar de p95 abaixo de 300 ms e falha abaixo de 1 por cento. A API é
sem estado e sem banco; o custo dominante é validar a entrada.
