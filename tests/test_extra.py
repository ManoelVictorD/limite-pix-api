import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from limite_pix_api.app import criar_app
from limite_pix_api.cli import main
from limite_pix_api.config import Config
from limite_pix_api.core import dados as modulo_dados

CORPO = {
    "tipo_conta": "pessoa_natural",
    "saldo_anterior": 1000,
    "creditos": [{"valor": 10000, "recebido_em": "2027-03-05T21:00:00"}],
    "pagamentos": [],
    "referencia": "2027-03-06T10:00:00",
}


def test_cli_simular_e_stdin(tmp_path: Path, capsys, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    entrada = tmp_path / "entrada.json"
    entrada.write_text(json.dumps(CORPO), encoding="utf-8")
    assert main(["simular-pagamento", "--entrada", str(entrada), "--valor", "9000"]) == 0
    assert json.loads(capsys.readouterr().out)["cabe_agora"] is False
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(CORPO)))
    assert main(["calcular"]) == 0
    assert json.loads(capsys.readouterr().out)["retido_centavos"] == 300000
    monkeypatch.setattr("sys.stdin", io.StringIO("nao-json"))
    assert main(["calcular"]) == 2
    capsys.readouterr()


def test_dados_invalidos_reprovam(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "regra-639.json").write_text('{"regra": {"teto_pessoa_natural_centavos": 1}}')
    monkeypatch.setenv("LIMITE_PIX_DADOS", str(tmp_path))
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
    (tmp_path / "frescor.json").write_text('{"atualizado_em": "2026-12-21", "validade_dias": 0}')
    with pytest.raises(ValueError):
        modulo_dados.carregar_frescor()


def test_api_janela_com_feriado_extra_e_corpo_grande() -> None:
    cliente = TestClient(
        criar_app(Config(limite_requisicoes_minuto=1000, tamanho_maximo_corpo_bytes=1024))
    )
    janela = cliente.get(
        "/v1/janela", params={"momento": "2027-03-03T10:00:00", "feriados_extras": "2027-03-03"}
    ).json()
    assert janela["em_janela_de_referencia"] is True
    assert janela["feriado"].startswith("Feriado extra")
    grande = cliente.post("/v1/calcular", content=b"x" * 4096, headers={"content-length": "4096"})
    assert grande.status_code == 413
