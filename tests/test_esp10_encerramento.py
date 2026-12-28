"""ESP-10 (2026-12-28): o servidor drena conexões com prazo declarado."""

from limite_pix_api.cli import PRAZO_DRENAGEM_SEGUNDOS, opcoes_do_servidor


def test_prazo_de_drenagem_declarado_e_positivo():
    assert PRAZO_DRENAGEM_SEGUNDOS == 12


def test_opcoes_do_servidor_carregam_a_drenagem():
    opcoes = opcoes_do_servidor("127.0.0.1", 8000)
    assert opcoes["host"] == "127.0.0.1"
    assert opcoes["port"] == 8000
    assert opcoes["timeout_graceful_shutdown"] == 12
