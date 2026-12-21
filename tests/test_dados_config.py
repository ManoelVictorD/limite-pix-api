import json
from datetime import date
from pathlib import Path

import pytest

from limite_pix_api.config import Config
from limite_pix_api.core.dados import carregar_frescor, carregar_regra, frescor_vencido

RAIZ = Path(__file__).resolve().parents[1]


def test_dados_da_regra_auditaveis() -> None:
    dados = carregar_regra()
    assert dados["regra"]["teto_pj_nao_autorizada_centavos"] == 3_000_000
    assert all(fonte["fonte"] and fonte["data_fonte"] for fonte in dados["fontes"])


def test_frescor_com_validade() -> None:
    frescor = carregar_frescor()
    assert frescor["valido_ate"] == "2027-01-20"
    assert frescor_vencido(date(2027, 1, 20)) is False
    assert frescor_vencido(date(2027, 1, 21)) is True


def test_config_do_ambiente(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LIMITE_PIX_PORTA", "9000")
    assert Config.do_ambiente().porta == 9000
    monkeypatch.setenv("LIMITE_PIX_PORTA", "abc")
    with pytest.raises(ValueError):
        Config.do_ambiente()
    monkeypatch.setenv("LIMITE_PIX_PORTA", "70000")
    with pytest.raises(ValueError):
        Config.do_ambiente()


def test_sem_residuo_nem_travessao_nos_materiais() -> None:
    proibidos = ["si" + "su", "en" + "em", "pro" + "uni", "fi" + "es", chr(8212)]
    for caminho in RAIZ.rglob("*"):
        if caminho.is_file() and caminho.suffix in {
            ".md",
            ".py",
            ".js",
            ".html",
            ".css",
            ".json",
            ".yml",
        }:
            if any(p in str(caminho) for p in ("visual-baselines", "node_modules", "reports")):
                continue
            texto = caminho.read_text(encoding="utf-8", errors="ignore").lower()
            for termo in proibidos:
                assert termo not in texto, f"{termo} em {caminho.relative_to(RAIZ)}"


def test_performance_nucleo() -> None:
    import time

    from limite_pix_api.core.calculo import calcular, entrada_de_dict

    entrada = entrada_de_dict(
        {
            "tipo_conta": "pessoa_natural",
            "saldo_anterior": 1000,
            "creditos": [{"valor": 100, "recebido_em": "2027-03-05T21:00:00"}] * 50,
            "pagamentos": [],
            "referencia": "2027-03-06T10:00:00",
        }
    )
    inicio = time.perf_counter()
    for _ in range(200):
        calcular(entrada)
    duracao_ms = (time.perf_counter() - inicio) * 1000 / 200
    assert duracao_ms < 50, f"núcleo lento: {duracao_ms:.2f} ms por cálculo"


def test_mutacao_configurada() -> None:
    config = json.loads((RAIZ / "mutation.config.json").read_text(encoding="utf-8"))
    assert config["break"] >= 80
    assert config["mutantes"]
