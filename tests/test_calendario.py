from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from limite_pix_api.core.calendario import (
    classificacao_do_momento,
    domingo_de_pascoa,
    eh_dia_util,
    feriados_do_ano,
    janela_do_momento,
    proximo_dia_util,
)

FUSO = ZoneInfo("America/Sao_Paulo")


def momento(texto: str) -> datetime:
    return datetime.fromisoformat(texto).replace(tzinfo=FUSO)


def test_pascoa_e_moveis_2027() -> None:
    assert domingo_de_pascoa(2027) == date(2027, 3, 28)
    feriados = feriados_do_ano(2027)
    assert feriados[date(2027, 2, 8)].startswith("Carnaval")
    assert feriados[date(2027, 2, 9)].startswith("Carnaval")
    assert feriados[date(2027, 3, 26)] == "Sexta-feira Santa"
    assert feriados[date(2027, 5, 27)].startswith("Corpus Christi")
    assert feriados[date(2027, 11, 20)].startswith("Dia Nacional de Zumbi")
    assert len(feriados) == 13


def test_ano_fora_do_intervalo() -> None:
    with pytest.raises(ValueError):
        feriados_do_ano(1800)


def test_dia_util_e_proximo() -> None:
    assert eh_dia_util(date(2027, 3, 8))  # segunda
    assert not eh_dia_util(date(2027, 3, 6))  # sábado
    assert not eh_dia_util(date(2027, 4, 21))  # Tiradentes, quarta
    assert proximo_dia_util(date(2027, 3, 5)) == date(2027, 3, 8)  # sexta -> segunda
    assert proximo_dia_util(date(2027, 4, 20)) == date(2027, 4, 22)  # pula o feriado


def test_janela_sexta_noite_funde_com_fim_de_semana() -> None:
    janela = janela_do_momento(momento("2027-03-05T21:00:00"))
    assert janela is not None
    assert janela.inicio == momento("2027-03-05T20:00:00")
    assert janela.fim == momento("2027-03-08T06:00:00")
    assert janela.tipos == ("noturno", "fim_de_semana")
    assert janela.liberacao == momento("2027-03-08T06:00:00")


def test_janela_noite_de_terca_libera_quarta_6h() -> None:
    janela = janela_do_momento(momento("2027-03-02T23:30:00"))
    assert janela is not None
    assert janela.tipos == ("noturno",)
    assert janela.liberacao == momento("2027-03-03T06:00:00")


def test_janela_madrugada_pertence_a_noite_anterior() -> None:
    janela = janela_do_momento(momento("2027-03-03T05:59:00"))
    assert janela is not None
    assert janela.inicio == momento("2027-03-02T20:00:00")
    assert janela.liberacao == momento("2027-03-03T06:00:00")


def test_fora_de_janela_dia_util_a_tarde() -> None:
    assert janela_do_momento(momento("2027-03-03T15:00:00")) is None
    assert janela_do_momento(momento("2027-03-03T06:00:00")) is None
    assert janela_do_momento(momento("2027-03-03T19:59:59")) is None
    assert janela_do_momento(momento("2027-03-03T20:00:00")) is not None


def test_feriado_quarta_funde_noites_e_libera_quinta() -> None:
    janela = janela_do_momento(momento("2027-04-21T09:00:00"))
    assert janela is not None
    assert janela.inicio == momento("2027-04-20T20:00:00")
    assert janela.fim == momento("2027-04-22T06:00:00")
    assert "feriado" in janela.tipos
    assert janela.liberacao == momento("2027-04-22T06:00:00")


def test_feriado_na_segunda_empurra_liberacao_para_terca() -> None:
    extras = frozenset({date(2027, 3, 8)})
    janela = janela_do_momento(momento("2027-03-06T15:00:00"), extras)
    assert janela is not None
    assert janela.liberacao == momento("2027-03-09T06:00:00")


def test_classificacao_completa() -> None:
    dados = classificacao_do_momento(momento("2027-04-21T09:00:00"))
    assert dados["em_janela_de_referencia"] is True
    assert dados["feriado"] == "Tiradentes"
    assert dados["dia_util"] is False
    fora = classificacao_do_momento(momento("2027-03-03T15:00:00"))
    assert fora["em_janela_de_referencia"] is False
    assert fora["janela"] is None
