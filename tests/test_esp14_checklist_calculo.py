"""ESP-14, teste baseado em lista de verificação (ISTQB CTFL v4.0,
seção 4.4.3), passada de 2026-12-28.

Regra central: o teto de uso do Pix recebido à noite, no fim de
semana e em feriado. Cobertura declarada: a lista cobre 7 de 7 itens
da regra, sendo crédito noturno acima do teto com retenção, saldo
anterior fora do teto, pagamento consumindo o teto acumulado,
crédito em horário comercial livre na hora, teto maior da conta PJ
não autorizada, pagamento que cabe e pagamento que não cabe na
simulação. Cada item é um teste executado.
"""

from limite_pix_api.core.calculo import calcular, entrada_de_dict, simular_pagamento

BASE = {
    "tipo_conta": "pessoa_natural",
    "saldo_anterior": 1000,
    "creditos": [{"valor": 10000, "recebido_em": "2027-03-05T21:00:00"}],
    "pagamentos": [],
    "referencia": "2027-03-06T10:00:00",
}


def _noturno_acima_do_teto_retem_o_excedente():
    r = calcular(entrada_de_dict(BASE))
    assert r["retido_centavos"] == 300_000
    assert r["disponivel_agora_centavos"] == 800_000
    assert r["proxima_liberacao"] == "2027-03-08T06:00:00-03:00"


def _saldo_anterior_nao_consome_teto():
    dados = {
        **BASE,
        "saldo_anterior": 50000,
        "creditos": [{"valor": 7000, "recebido_em": "2027-03-05T21:00:00"}],
    }
    r = calcular(entrada_de_dict(dados))
    assert r["retido_centavos"] == 0
    assert r["disponivel_agora_centavos"] == 5_700_000


def _pagamento_consome_teto_acumulado():
    dados = {
        **BASE,
        "saldo_anterior": 0,
        "pagamentos": [{"valor": 2000, "comandado_em": "2027-03-06T09:00:00"}],
    }
    r = calcular(entrada_de_dict(dados))
    assert r["disponivel_agora_centavos"] == 500_000
    assert r["janelas"][0]["teto_restante_centavos"] == 500_000


def _horario_comercial_livre_na_hora():
    dados = {
        **BASE,
        "creditos": [{"valor": 50000, "recebido_em": "2027-03-03T15:00:00"}],
        "referencia": "2027-03-03T16:00:00",
    }
    r = calcular(entrada_de_dict(dados))
    assert r["retido_centavos"] == 0
    assert r["creditos_fora_de_janela_centavos"] == 5_000_000


def _pj_nao_autorizada_tem_teto_maior():
    dados = {**BASE, "tipo_conta": "pj_nao_autorizada", "saldo_anterior": 5000}
    r = calcular(entrada_de_dict(dados))
    assert r["teto"] == "R$ 30.000,00"
    assert r["retido_centavos"] == 0


def _simulacao_pagamento_que_cabe():
    r = simular_pagamento(entrada_de_dict(BASE), 500_000)
    assert r["cabe_agora"] is True


def _simulacao_pagamento_que_nao_cabe():
    r = simular_pagamento(entrada_de_dict(BASE), 900_000)
    assert r["cabe_agora"] is False


LISTA = [
    ("crédito noturno acima do teto retém o excedente", _noturno_acima_do_teto_retem_o_excedente),
    ("saldo anterior não consome o teto da janela", _saldo_anterior_nao_consome_teto),
    ("pagamento já comandado consome o teto acumulado", _pagamento_consome_teto_acumulado),
    ("crédito em horário comercial fica livre na hora", _horario_comercial_livre_na_hora),
    ("conta PJ não autorizada usa o teto de 30 mil", _pj_nao_autorizada_tem_teto_maior),
    ("simulação aprova pagamento dentro do disponível", _simulacao_pagamento_que_cabe),
    ("simulação recusa pagamento acima do disponível", _simulacao_pagamento_que_nao_cabe),
]


def test_lista_de_verificacao_do_calculo_completa():
    assert len(LISTA) == 7
    for nome, verificar in LISTA:
        verificar()
        assert nome
