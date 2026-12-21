# Dicionário de dados

| Campo | Tipo | Significado |
| --- | --- | --- |
| tipo_conta | texto | pessoa_natural, pj_nao_autorizada ou pj_autorizada |
| saldo_anterior | reais | Saldo que já existia antes da janela; não consome o teto |
| creditos[].valor | reais | Valor recebido |
| creditos[].recebido_em | data e hora ISO 8601 | Momento do crédito; sem fuso vale America/Sao_Paulo |
| pagamentos[].valor | reais | Pagamento comandado, inclusive agendado para a janela |
| pagamentos[].comandado_em | data e hora ISO 8601 | Momento do comando ou da execução agendada |
| referencia | data e hora ISO 8601 | Momento da conferência |
| limite_personalizado | reais | Limite maior declarado, admitido com diligência da instituição |
| adesao_antecipada | booleano | Adoção antecipada declarada em janeiro e fevereiro de 2027 |
| feriados_extras | lista de datas | Feriado estadual ou municipal, AAAA-MM-DD |
| disponivel_agora_centavos | inteiro | Saldo anterior mais créditos menos pagamentos menos retido |
| retido_centavos | inteiro | Excedente dos créditos sobre o teto, ainda não liberado |
| proxima_liberacao | data e hora com fuso | 6h do primeiro dia útil seguinte, ou nulo sem retenção |
