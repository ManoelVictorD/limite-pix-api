# Retorno de versão

Sem banco e sem migração: voltar é publicar a tag anterior. Dado da
regra volta junto com o código, porque mora no repositório.

## Drill exercitado

Este procedimento é exercitado de verdade pelo script de drill, que
publica o artefato, injeta uma versão defeituosa, confirma a
detecção pelo health-check, executa o retorno e mede o RTO. Roda no
CI em todo push (job `drill-rollback`) e a execução registrada com
data, tempos e resultado está em `docs/DRILL-ROLLBACK.md`.
