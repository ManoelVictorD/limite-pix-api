import pytest

from limite_pix_api.core.calculo import (
    ErroDeEntrada,
    calcular,
    entrada_de_dict,
    formatar_reais,
    para_centavos,
    simular_pagamento,
)

BASE = {
    "tipo_conta": "pessoa_natural",
    "saldo_anterior": 1000,
    "creditos": [{"valor": 10000, "recebido_em": "2027-03-05T21:00:00"}],
    "pagamentos": [],
    "referencia": "2027-03-06T10:00:00",
}


def test_caso_central_sexta_noite() -> None:
    resultado = calcular(entrada_de_dict(BASE))
    assert resultado["disponivel_agora_centavos"] == 800_000
    assert resultado["retido_centavos"] == 300_000
    assert resultado["proxima_liberacao"] == "2027-03-08T06:00:00-03:00"
    assert resultado["teto"] == "R$ 7.000,00"
    assert resultado["vigencia"]["estado"] == "obrigatorio"  # type: ignore[index]


def test_saldo_anterior_nao_consome_teto() -> None:
    dados = {
        **BASE,
        "saldo_anterior": 50000,
        "creditos": [{"valor": 7000, "recebido_em": "2027-03-05T21:00:00"}],
    }
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["retido_centavos"] == 0
    assert resultado["disponivel_agora_centavos"] == 5_700_000


def test_pagamentos_consomem_teto_acumulado() -> None:
    dados = {
        **BASE,
        "saldo_anterior": 0,
        "pagamentos": [{"valor": 2000, "comandado_em": "2027-03-06T09:00:00"}],
    }
    resultado = calcular(entrada_de_dict(dados))
    # Saldo 10000 - 2000 pagos - 3000 retidos = 5000 usáveis agora.
    assert resultado["disponivel_agora_centavos"] == 500_000
    assert resultado["retido_centavos"] == 300_000
    janela = resultado["janelas"][0]  # type: ignore[index]
    assert janela["teto_restante_centavos"] == 500_000


def test_credito_fora_de_janela_disponivel_na_hora() -> None:
    dados = {
        **BASE,
        "creditos": [{"valor": 50000, "recebido_em": "2027-03-03T15:00:00"}],
        "referencia": "2027-03-03T16:00:00",
    }
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["retido_centavos"] == 0
    assert resultado["creditos_fora_de_janela_centavos"] == 5_000_000


def test_pj_nao_autorizada_teto_30_mil() -> None:
    dados = {
        **BASE,
        "tipo_conta": "pj_nao_autorizada",
        "saldo_anterior": 5000,
        "creditos": [
            {"valor": 30000, "recebido_em": "2027-03-06T15:00:00"},
            {"valor": 15000, "recebido_em": "2027-03-07T11:00:00"},
        ],
        "pagamentos": [{"valor": 20000, "comandado_em": "2027-03-07T12:00:00"}],
        "referencia": "2027-03-07T18:00:00",
    }
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["teto_centavos"] == 3_000_000
    assert resultado["retido_centavos"] == 1_500_000
    assert resultado["disponivel_agora_centavos"] == 1_500_000


def test_pj_autorizada_fora_do_teto() -> None:
    dados = {**BASE, "tipo_conta": "pj_autorizada"}
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["teto_centavos"] is None
    assert resultado["retido_centavos"] == 0


def test_limite_personalizado_declarado() -> None:
    dados = {**BASE, "limite_personalizado": 20000}
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["retido_centavos"] == 0
    assert resultado["teto_origem"] == "personalizado_declarado"


def test_antes_da_vigencia_e_simulacao() -> None:
    dados = {
        **BASE,
        "creditos": [{"valor": 10000, "recebido_em": "2026-12-18T21:00:00"}],
        "referencia": "2026-12-19T10:00:00",
    }
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["vigencia"]["estado"] == "ainda_nao_vigente"  # type: ignore[index]
    assert resultado["retido_centavos"] == 0


def test_adesao_antecipada_janeiro() -> None:
    base = {
        **BASE,
        "creditos": [{"valor": 10000, "recebido_em": "2027-01-15T21:00:00"}],
        "referencia": "2027-01-16T10:00:00",
    }
    sem = calcular(entrada_de_dict(base))
    assert sem["retido_centavos"] == 0
    com = calcular(entrada_de_dict({**base, "adesao_antecipada": True}))
    assert com["retido_centavos"] == 300_000
    assert com["vigencia"]["estado"] == "adesao_antecipada"  # type: ignore[index]


def test_janela_ja_liberada_nao_retem() -> None:
    dados = {**BASE, "referencia": "2027-03-08T06:00:00"}
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["retido_centavos"] == 0
    assert resultado["disponivel_agora_centavos"] == 1_100_000


def test_feriado_extra_municipal() -> None:
    dados = {
        **BASE,
        "creditos": [{"valor": 10000, "recebido_em": "2027-03-03T10:00:00"}],
        "referencia": "2027-03-03T12:00:00",
        "feriados_extras": ["2027-03-03"],
    }
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["retido_centavos"] == 300_000
    assert resultado["proxima_liberacao"] == "2027-03-04T06:00:00-03:00"


def test_simular_pagamento_cabe_e_nao_cabe() -> None:
    entrada = entrada_de_dict(BASE)
    assert simular_pagamento(entrada, 800_000)["cabe_agora"] is True
    nao = simular_pagamento(entrada, 800_001)
    assert nao["cabe_agora"] is False
    assert nao["falta_centavos"] == 1
    assert "fracionar" in str(nao["explicacao"]).lower()


def test_para_centavos_sem_float() -> None:
    assert para_centavos("10000,50", "x") == 1_000_050
    assert para_centavos(0.1, "x") == 10
    assert formatar_reais(1_234_567) == "R$ 12.345,67"
    assert formatar_reais(-500) == "-R$ 5,00"
    for invalido in ["abc", "-1", "1.234", None, True, "9999999999"]:
        with pytest.raises(ErroDeEntrada):
            para_centavos(invalido, "x")


def test_entradas_invalidas() -> None:
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict({"tipo_conta": "desconhecido"})
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict(
            {"tipo_conta": "pessoa_natural", "creditos": [{"valor": 1, "recebido_em": "ontem"}]}
        )
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict({"tipo_conta": "pessoa_natural", "feriados_extras": ["03/03/2027"]})
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict("nao e objeto")  # type: ignore[arg-type]
    muitos = [{"valor": 1, "recebido_em": "2027-03-05T21:00:00"}] * 501
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict({**BASE, "creditos": muitos})


def test_momento_com_fuso_convertido() -> None:
    # 2027-03-06T00:30Z é 2027-03-05T21:30 em Brasília: dentro da janela.
    dados = {**BASE, "creditos": [{"valor": 10000, "recebido_em": "2027-03-06T00:30:00Z"}]}
    resultado = calcular(entrada_de_dict(dados))
    assert resultado["retido_centavos"] == 300_000
