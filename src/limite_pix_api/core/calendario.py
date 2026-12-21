"""Calendário bancário brasileiro e janelas de referência da Resolução BCB nº 639.

Períodos de referência (art. 2º-C, § 11, da Resolução BCB nº 142/2021, com a
redação da Resolução BCB nº 639, de 18/12/2026), mesmo com sobreposição:
noturno das 20h às 6h do dia seguinte, fim de semana da 0h de sábado às 24h
de domingo e feriado da 0h às 24h. Janelas que se tocam ou se sobrepõem são
fundidas numa janela contínua: sexta 21h até segunda 6h é uma janela só,
porque a noite de sexta encosta no fim de semana e a noite de domingo
encosta na segunda. A liberação do excedente é às 6h do primeiro dia útil
seguinte ao início da janela (nota do Banco Central de 18/12/2026).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from zoneinfo import ZoneInfo

FUSO = ZoneInfo("America/Sao_Paulo")
HORA_INICIO_NOTURNO = time(20, 0)
HORA_FIM_NOTURNO = time(6, 0)
HORA_LIBERACAO = time(6, 0)

# Feriados nacionais fixos (Lei nº 662/1949, Lei nº 6.802/1980, Lei
# nº 10.607/2002 e Lei nº 14.759/2023, que incluiu 20 de novembro).
FERIADOS_FIXOS: dict[tuple[int, int], str] = {
    (1, 1): "Confraternização Universal",
    (4, 21): "Tiradentes",
    (5, 1): "Dia do Trabalho",
    (9, 7): "Independência",
    (10, 12): "Nossa Senhora Aparecida",
    (11, 2): "Finados",
    (11, 15): "Proclamação da República",
    (11, 20): "Dia Nacional de Zumbi e da Consciência Negra",
    (12, 25): "Natal",
}


def domingo_de_pascoa(ano: int) -> date:
    """Computus gregoriano (algoritmo de Meeus/Jones/Butcher)."""
    a = ano % 19
    b, c = divmod(ano, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    mes = (h + l_ - 7 * m + 114) // 31
    dia = ((h + l_ - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)


@lru_cache(maxsize=64)
def feriados_do_ano(ano: int) -> dict[date, str]:
    """Feriados nacionais e dias sem expediente bancário do ano.

    Além dos feriados nacionais fixos, entram os dias em que não há
    expediente bancário segundo o calendário da Febraban: segunda e terça
    de Carnaval, Sexta-feira Santa e Corpus Christi. A Quarta-feira de
    Cinzas tem expediente a partir do meio-dia e não entra como feriado
    integral; quem precisar pode informá-la como feriado extra.
    """
    if not 1900 <= ano <= 2200:
        raise ValueError("ano fora do intervalo suportado (1900 a 2200)")
    feriados = {date(ano, mes, dia): nome for (mes, dia), nome in FERIADOS_FIXOS.items()}
    pascoa = domingo_de_pascoa(ano)
    feriados[pascoa - timedelta(days=48)] = "Carnaval (segunda-feira, sem expediente bancário)"
    feriados[pascoa - timedelta(days=47)] = "Carnaval (terça-feira, sem expediente bancário)"
    feriados[pascoa - timedelta(days=2)] = "Sexta-feira Santa"
    feriados[pascoa + timedelta(days=60)] = "Corpus Christi (sem expediente bancário)"
    return dict(sorted(feriados.items()))


def eh_dia_util(dia: date, feriados_extras: frozenset[date] = frozenset()) -> bool:
    return dia.weekday() < 5 and dia not in feriados_do_ano(dia.year) and dia not in feriados_extras


def proximo_dia_util(dia: date, feriados_extras: frozenset[date] = frozenset()) -> date:
    """Primeiro dia útil estritamente depois de ``dia``."""
    candidato = dia + timedelta(days=1)
    while not eh_dia_util(candidato, feriados_extras):
        candidato += timedelta(days=1)
    return candidato


def nome_do_feriado(dia: date, feriados_extras: frozenset[date] = frozenset()) -> str | None:
    nome = feriados_do_ano(dia.year).get(dia)
    if nome:
        return nome
    if dia in feriados_extras:
        return "Feriado extra informado (estadual, municipal ou local)"
    return None


@dataclass(frozen=True)
class Janela:
    """Janela contínua de referência já fundida, com liberação calculada."""

    inicio: datetime
    fim: datetime
    tipos: tuple[str, ...]
    liberacao: datetime

    def contem(self, momento: datetime) -> bool:
        return self.inicio <= momento < self.fim


def _intervalos_do_dia(
    dia: date, feriados_extras: frozenset[date]
) -> list[tuple[datetime, datetime, str]]:
    intervalos: list[tuple[datetime, datetime, str]] = []
    meia_noite = datetime.combine(dia, time(0, 0), tzinfo=FUSO)
    # Noturno que começa neste dia: 20h de hoje às 6h de amanhã.
    intervalos.append(
        (
            datetime.combine(dia, HORA_INICIO_NOTURNO, tzinfo=FUSO),
            datetime.combine(dia + timedelta(days=1), HORA_FIM_NOTURNO, tzinfo=FUSO),
            "noturno",
        )
    )
    if dia.weekday() == 5:  # sábado: 0h de sábado às 24h de domingo
        intervalos.append((meia_noite, meia_noite + timedelta(days=2), "fim_de_semana"))
    if nome_do_feriado(dia, feriados_extras):
        intervalos.append((meia_noite, meia_noite + timedelta(days=1), "feriado"))
    return intervalos


@lru_cache(maxsize=1024)
def janela_do_momento(
    momento: datetime, feriados_extras: frozenset[date] = frozenset()
) -> Janela | None:
    """Janela de referência que contém o momento, ou None fora de janela.

    Coleta os intervalos de uma vizinhança de dias suficiente para fundir
    cadeias longas (feriado colado em fim de semana colado em feriado) e
    devolve a janela fundida que contém o momento.
    """
    local = momento.astimezone(FUSO)
    dia = local.date()
    intervalos: list[tuple[datetime, datetime, str]] = []
    for deslocamento in range(-10, 11):
        intervalos.extend(_intervalos_do_dia(dia + timedelta(days=deslocamento), feriados_extras))
    intervalos.sort(key=lambda item: item[0])

    fundidas: list[list[object]] = []
    for inicio, fim, tipo in intervalos:
        if fundidas and inicio <= fundidas[-1][1]:  # type: ignore[operator]
            atual = fundidas[-1]
            if fim > atual[1]:  # type: ignore[operator]
                atual[1] = fim
            tipos = atual[2]  # type: ignore[assignment]
            if tipo not in tipos:  # type: ignore[operator]
                tipos.append(tipo)  # type: ignore[attr-defined]
        else:
            fundidas.append([inicio, fim, [tipo]])

    for inicio, fim, tipos in fundidas:
        if inicio <= local < fim:  # type: ignore[operator]
            liberacao_dia = proximo_dia_util(inicio.date(), feriados_extras)  # type: ignore[attr-defined]
            liberacao = datetime.combine(liberacao_dia, HORA_LIBERACAO, tzinfo=FUSO)
            # A liberação nunca é antes do fim da janela: se a cadeia de
            # feriados passar do primeiro dia útil calculado (não passa,
            # por construção), o fim da janela manda.
            if liberacao < fim:  # type: ignore[operator]
                liberacao = fim  # type: ignore[assignment]
            ordem = ("noturno", "fim_de_semana", "feriado")
            tipos_ordenados = tuple(t for t in ordem if t in tipos)  # type: ignore[operator]
            return Janela(
                inicio=inicio,  # type: ignore[arg-type]
                fim=fim,  # type: ignore[arg-type]
                tipos=tipos_ordenados,
                liberacao=liberacao,
            )
    return None


def classificacao_do_momento(
    momento: datetime, feriados_extras: frozenset[date] = frozenset()
) -> dict[str, object]:
    local = momento.astimezone(FUSO)
    janela = janela_do_momento(local, feriados_extras)
    return {
        "momento": local.isoformat(),
        "fuso": "America/Sao_Paulo",
        "em_janela_de_referencia": janela is not None,
        "dia_util": eh_dia_util(local.date(), feriados_extras),
        "feriado": nome_do_feriado(local.date(), feriados_extras),
        "janela": (
            {
                "inicio": janela.inicio.isoformat(),
                "fim": janela.fim.isoformat(),
                "tipos": list(janela.tipos),
                "liberacao_do_excedente": janela.liberacao.isoformat(),
            }
            if janela
            else None
        ),
    }
