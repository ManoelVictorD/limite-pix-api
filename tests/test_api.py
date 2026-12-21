from fastapi.testclient import TestClient

from limite_pix_api.app import criar_app
from limite_pix_api.config import Config

cliente = TestClient(criar_app(Config(limite_requisicoes_minuto=1000)))
CORPO = {
    "tipo_conta": "pessoa_natural",
    "saldo_anterior": 1000,
    "creditos": [{"valor": 10000, "recebido_em": "2027-03-05T21:00:00"}],
    "pagamentos": [],
    "referencia": "2027-03-06T10:00:00",
}


def test_health_e_cabecalhos_de_seguranca() -> None:
    resposta = cliente.get("/health")
    assert resposta.status_code == 200
    assert resposta.json()["status"] == "ok"
    assert resposta.headers["x-content-type-options"] == "nosniff"
    assert resposta.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in resposta.headers["content-security-policy"]


def test_regra_com_fonte_e_etag() -> None:
    resposta = cliente.get("/v1/regra")
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["regra"]["teto_pessoa_natural_centavos"] == 700000
    assert corpo["regra"]["obrigatorio_desde"] == "2027-03-01"
    etag = resposta.headers["etag"]
    assert cliente.get("/v1/regra", headers={"if-none-match": etag}).status_code == 304


def test_fontes_e_metodologia() -> None:
    fontes = cliente.get("/v1/fontes").json()["fontes"]
    assert fontes and all(f["data_conferencia"] for f in fontes)
    metodologia = cliente.get("/v1/metodologia").json()
    assert any("saldo anterior" in item.lower() for item in metodologia["modelo_declarado"])


def test_feriados_e_janela() -> None:
    feriados = cliente.get("/v1/feriados", params={"ano": 2027}).json()["feriados"]
    assert {"data": "2027-04-21", "nome": "Tiradentes"} in feriados
    assert cliente.get("/v1/feriados", params={"ano": 1800}).status_code == 422
    janela = cliente.get("/v1/janela", params={"momento": "2027-03-05T21:00:00"}).json()
    assert janela["em_janela_de_referencia"] is True
    assert janela["janela"]["liberacao_do_excedente"].startswith("2027-03-08T06:00")
    assert cliente.get("/v1/janela", params={"momento": "ontem"}).status_code == 422


def test_calcular_e_simular() -> None:
    resultado = cliente.post("/v1/calcular", json=CORPO)
    assert resultado.status_code == 200
    assert resultado.json()["retido_centavos"] == 300000
    simulacao = cliente.post("/v1/simular-pagamento", json={**CORPO, "valor_pagamento": 9000})
    assert simulacao.json()["cabe_agora"] is False
    assert simulacao.json()["falta_centavos"] == 100000


def test_erros_sem_eco() -> None:
    resposta = cliente.post("/v1/calcular", json={"tipo_conta": "<script>alert(1)</script>"})
    assert resposta.status_code == 422
    assert "<script>" not in resposta.text
    assert cliente.post("/v1/calcular", content=b"nao-json").status_code == 422
    assert cliente.get("/v1/inexistente").status_code == 404
    assert cliente.delete("/v1/regra").status_code == 405


def test_openapi_publicado() -> None:
    esquema = cliente.get("/openapi.json").json()
    for rota in ("/v1/calcular", "/v1/simular-pagamento", "/v1/janela", "/v1/feriados"):
        assert rota in esquema["paths"]


def test_rate_limit_e_corpo_grande() -> None:
    limitado = TestClient(criar_app(Config(limite_requisicoes_minuto=2)))
    assert limitado.get("/health").status_code == 200
    assert limitado.get("/health").status_code == 200
    assert limitado.get("/health").status_code == 429
    pequeno = TestClient(criar_app(Config(tamanho_maximo_corpo_bytes=1024)))
    grande = pequeno.post("/v1/calcular", content=b"x" * 2048)
    assert grande.status_code in (413, 422)
