"""Cálculo do teto de uso do dinheiro recebido fora do expediente.

Regra (Resolução BCB nº 639, de 18/12/2026, que cria o art. 2º-C na
Resolução BCB nº 142/2021): recursos recebidos no período noturno (20h às
6h), no fim de semana ou em feriado só podem ser usados em transações de
pagamento até o teto acumulado de R$ 7.000,00 para pessoa natural
(inclusive empresário individual) e R$ 30.000,00 para pessoa jurídica não
autorizada pelo Banco Central. O excedente libera às 6h do primeiro dia
útil seguinte. Só contam os recursos creditados na janela: o saldo que já
existia antes dela fica fora do cálculo (§ 8º) e limite de crédito
pré-aprovado não é saldo anterior (§ 9º). Pagamentos comandados na janela,
inclusive agendados para executar nela (§ 2º e § 10), consomem o teto.
Limite maior é admitido a pedido do cliente, com diligência da instituição
(§ 1º): entra aqui como limite personalizado declarado.

Dinheiro é inteiro em centavos em todo o núcleo. Nada de float.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import cast

from .calendario import FUSO, Janela, janela_do_momento

TETO_PESSOA_NATURAL_CENTAVOS = 700_000
TETO_PJ_NAO_AUTORIZADA_CENTAVOS = 3_000_000
VALOR_MAXIMO_CENTAVOS = 99_999_999_999  # R$ 999.999.999,99 por lançamento
MAX_LANCAMENTOS = 500

TIPOS_CONTA = ("pessoa_natural", "pj_nao_autorizada", "pj_autorizada")
INICIO_ADESAO_ANTECIPADA = date(2027, 1, 1)
INICIO_OBRIGATORIO = date(2027, 3, 1)


class ErroDeEntrada(ValueError):
    """Entrada inválida com código estável para a API traduzir sem eco."""


def para_centavos(valor: object, campo: str) -> int:
    """Converte reais (número ou texto) para centavos inteiros, sem float."""
    if isinstance(valor, bool) or valor is None:
        raise ErroDeEntrada(f"{campo}: valor monetário inválido")
    try:
        decimal = Decimal(str(valor).strip().replace(",", "."))
    except (InvalidOperation, ValueError):
        raise ErroDeEntrada(f"{campo}: valor monetário inválido") from None
    if not decimal.is_finite():
        raise ErroDeEntrada(f"{campo}: valor monetário inválido")
    centavos = decimal * 100
    if centavos != centavos.to_integral_value():
        raise ErroDeEntrada(f"{campo}: use no máximo duas casas decimais")
    resultado = int(centavos)
    if resultado < 0:
        raise ErroDeEntrada(f"{campo}: valor não pode ser negativo")
    if resultado > VALOR_MAXIMO_CENTAVOS:
        raise ErroDeEntrada(f"{campo}: valor acima do máximo suportado")
    return resultado


def formatar_reais(centavos: int) -> str:
    sinal = "-" if centavos < 0 else ""
    absoluto = abs(centavos)
    inteiro = f"{absoluto // 100:,}".replace(",", ".")
    return f"{sinal}R$ {inteiro},{absoluto % 100:02d}"


def analisar_momento(valor: object, campo: str) -> datetime:
    """Data e hora ISO 8601; sem fuso, vale America/Sao_Paulo (declarado)."""
    if not isinstance(valor, str) or not valor.strip():
        raise ErroDeEntrada(f"{campo}: data e hora ISO 8601 obrigatórias")
    texto = valor.strip().replace("Z", "+00:00")
    try:
        momento = datetime.fromisoformat(texto)
    except ValueError:
        raise ErroDeEntrada(f"{campo}: data e hora ISO 8601 inválidas") from None
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=FUSO)
    return momento.astimezone(FUSO)


def analisar_feriados_extras(valor: object) -> frozenset[date]:
    if valor is None:
        return frozenset()
    if not isinstance(valor, list) or len(valor) > 366:
        raise ErroDeEntrada("feriados_extras: lista de datas AAAA-MM-DD")
    datas: set[date] = set()
    for item in valor:
        try:
            datas.add(date.fromisoformat(str(item)))
        except ValueError:
            raise ErroDeEntrada("feriados_extras: data inválida, use AAAA-MM-DD") from None
    return frozenset(datas)


@dataclass(frozen=True)
class Lancamento:
    valor_centavos: int
    momento: datetime


@dataclass
class JanelaCalculada:
    janela: Janela
    creditos_centavos: int = 0
    pagamentos_centavos: int = 0
    quantidade_creditos: int = 0


@dataclass(frozen=True)
class EntradaCalculo:
    tipo_conta: str
    saldo_anterior_centavos: int
    creditos: tuple[Lancamento, ...]
    pagamentos: tuple[Lancamento, ...]
    referencia: datetime
    limite_personalizado_centavos: int | None = None
    adesao_antecipada: bool = False
    feriados_extras: frozenset[date] = field(default_factory=frozenset)


def teto_padrao_centavos(tipo_conta: str) -> int | None:
    if tipo_conta == "pessoa_natural":
        return TETO_PESSOA_NATURAL_CENTAVOS
    if tipo_conta == "pj_nao_autorizada":
        return TETO_PJ_NAO_AUTORIZADA_CENTAVOS
    return None  # instituição autorizada: fora do teto do art. 2º-C


def vigencia(referencia: datetime, adesao_antecipada: bool) -> dict[str, object]:
    dia = referencia.date()
    if dia >= INICIO_OBRIGATORIO:
        estado, vale = "obrigatorio", True
        texto = "Regra obrigatória desde 01/03/2027 (Resolução BCB nº 639, art. 3º, II)."
    elif dia >= INICIO_ADESAO_ANTECIPADA and adesao_antecipada:
        estado, vale = "adesao_antecipada", True
        texto = "Adoção antecipada declarada, facultada de 01/01/2027 a 28/02/2027 (art. 2º, II)."
    elif dia >= INICIO_ADESAO_ANTECIPADA:
        estado, vale = "informacao_e_adesao", False
        texto = (
            "De 01/01/2027 a 28/02/2027 a instituição informa e faculta a adoção "
            "antecipada; sem adesão, o teto ainda não obriga (art. 2º)."
        )
    else:
        estado, vale = "ainda_nao_vigente", False
        texto = (
            "Antes de 01/01/2027 a regra não vigora; o cálculo é simulação do "
            "que passa a valer com a adesão antecipada ou em 01/03/2027."
        )
    return {"estado": estado, "teto_aplicavel": vale, "explicacao": texto}


def _agrupar(
    lancamentos: tuple[Lancamento, ...], feriados_extras: frozenset[date]
) -> dict[datetime, JanelaCalculada]:
    grupos: dict[datetime, JanelaCalculada] = {}
    for lancamento in lancamentos:
        janela = janela_do_momento(lancamento.momento, feriados_extras)
        if janela is None:
            continue
        grupo = grupos.setdefault(janela.inicio, JanelaCalculada(janela=janela))
        grupo.creditos_centavos += lancamento.valor_centavos
        grupo.quantidade_creditos += 1
    return grupos


def calcular(entrada: EntradaCalculo) -> dict[str, object]:
    """Disponível agora, retido e liberação, janela a janela.

    Modelo declarado: pagamentos informados são os comandados na janela
    (inclusive agendados para executar nela) e consomem o teto acumulado;
    o saldo anterior à janela está sempre disponível e não consome teto.
    Crédito fora de janela está disponível na hora. Janela já liberada na
    referência não retém nada.
    """
    if entrada.tipo_conta not in TIPOS_CONTA:
        raise ErroDeEntrada("tipo_conta: use pessoa_natural, pj_nao_autorizada ou pj_autorizada")
    if len(entrada.creditos) > MAX_LANCAMENTOS or len(entrada.pagamentos) > MAX_LANCAMENTOS:
        raise ErroDeEntrada(f"no máximo {MAX_LANCAMENTOS} lançamentos por lista")

    teto = entrada.limite_personalizado_centavos
    if teto is None:
        teto = teto_padrao_centavos(entrada.tipo_conta)
    vig = vigencia(entrada.referencia, entrada.adesao_antecipada)
    teto_vale = bool(vig["teto_aplicavel"]) and teto is not None

    grupos = _agrupar(entrada.creditos, entrada.feriados_extras)
    for pagamento in entrada.pagamentos:
        janela = janela_do_momento(pagamento.momento, entrada.feriados_extras)
        if janela is None:
            continue
        grupo = grupos.setdefault(janela.inicio, JanelaCalculada(janela=janela))
        grupo.pagamentos_centavos += pagamento.valor_centavos

    creditos_fora = sum(
        item.valor_centavos
        for item in entrada.creditos
        if janela_do_momento(item.momento, entrada.feriados_extras) is None
    )

    retido = 0
    janelas_saida: list[dict[str, object]] = []
    proxima_liberacao: datetime | None = None

    for grupo in sorted(grupos.values(), key=lambda g: g.janela.inicio):
        janela = grupo.janela
        liberada = entrada.referencia >= janela.liberacao
        if teto is None or not teto_vale or liberada:
            disponivel_janela = grupo.creditos_centavos
            retido_janela = 0
            teto_restante = None
        else:
            teto_restante = max(teto - grupo.pagamentos_centavos, 0)
            disponivel_janela = min(grupo.creditos_centavos, teto_restante)
            # Retido é o excedente dos créditos sobre o teto da janela,
            # tenha o teto já sido usado em pagamentos ou não.
            retido_janela = max(grupo.creditos_centavos - teto, 0)
        retido += retido_janela
        if retido_janela > 0 and (
            proxima_liberacao is None or janela.liberacao < proxima_liberacao
        ):
            proxima_liberacao = janela.liberacao
        janelas_saida.append(
            {
                "inicio": janela.inicio.isoformat(),
                "fim": janela.fim.isoformat(),
                "tipos": list(janela.tipos),
                "liberacao_do_excedente": janela.liberacao.isoformat(),
                "ja_liberada_na_referencia": liberada,
                "creditos_centavos": grupo.creditos_centavos,
                "creditos": formatar_reais(grupo.creditos_centavos),
                "quantidade_creditos": grupo.quantidade_creditos,
                "pagamentos_comandados_centavos": grupo.pagamentos_centavos,
                "teto_restante_centavos": teto_restante,
                "disponivel_dos_creditos_centavos": disponivel_janela,
                "retido_centavos": retido_janela,
                "retido": formatar_reais(retido_janela),
            }
        )

    total_creditos = sum(item.valor_centavos for item in entrada.creditos)
    total_pagamentos = sum(item.valor_centavos for item in entrada.pagamentos)
    # Disponível agora é o saldo depois dos pagamentos já comandados,
    # menos o que segue retido nas janelas ainda não liberadas.
    disponivel = entrada.saldo_anterior_centavos + total_creditos - total_pagamentos - retido
    return {
        "tipo_conta": entrada.tipo_conta,
        "referencia": entrada.referencia.isoformat(),
        "vigencia": vig,
        "teto_centavos": teto,
        "teto": formatar_reais(teto) if teto is not None else None,
        "teto_origem": (
            "personalizado_declarado"
            if entrada.limite_personalizado_centavos is not None
            else ("padrao_resolucao_639" if teto is not None else "fora_do_teto")
        ),
        "saldo_anterior_centavos": entrada.saldo_anterior_centavos,
        "total_creditos_centavos": total_creditos,
        "creditos_fora_de_janela_centavos": creditos_fora,
        "total_pagamentos_centavos": total_pagamentos,
        "disponivel_agora_centavos": disponivel,
        "disponivel_agora": formatar_reais(disponivel),
        "retido_centavos": retido,
        "retido": formatar_reais(retido),
        "proxima_liberacao": proxima_liberacao.isoformat() if proxima_liberacao else None,
        "janelas": janelas_saida,
        "avisos": _avisos(entrada, teto, teto_vale),
    }


def _avisos(entrada: EntradaCalculo, teto: int | None, teto_vale: bool) -> list[str]:
    avisos = [
        "Saldo anterior à janela não consome o teto (art. 2º-C, § 8º); "
        "limite de crédito pré-aprovado não é saldo anterior (§ 9º).",
        "Pagamentos agendados para executar na janela também consomem o teto (§ 2º).",
        "A instituição pode adotar diligência reforçada 2h antes e 2h depois "
        "da janela (§ 12); isso não muda o teto calculado aqui.",
    ]
    if teto is None:
        avisos.append(
            "Pessoa jurídica autorizada pelo Banco Central está fora dos tetos "
            "do art. 2º-C; nada é retido por esta regra."
        )
    if entrada.limite_personalizado_centavos is not None:
        avisos.append(
            "Limite personalizado declarado: a norma admite limite maior a pedido "
            "do cliente, com diligência e avaliação de risco da instituição (§ 1º)."
        )
    if not teto_vale and teto is not None:
        avisos.append("Na referência informada o teto ainda não obriga; valores são simulação.")
    return avisos


def simular_pagamento(entrada: EntradaCalculo, valor_centavos: int) -> dict[str, object]:
    """Cabe um pagamento agora, sem fracionar para contornar o teto (§ 10)?"""
    resultado = calcular(entrada)
    disponivel = cast(int, resultado["disponivel_agora_centavos"])
    cabe = valor_centavos <= disponivel
    return {
        "valor_centavos": valor_centavos,
        "valor": formatar_reais(valor_centavos),
        "cabe_agora": cabe,
        "falta_centavos": max(valor_centavos - disponivel, 0),
        "disponivel_agora_centavos": disponivel,
        "retido_centavos": resultado["retido_centavos"],
        "proxima_liberacao": resultado["proxima_liberacao"],
        "explicacao": (
            "O valor cabe no disponível agora."
            if cabe
            else "O valor passa do disponível agora; a parte retida libera na "
            "próxima liberação indicada. Fracionar para contornar o teto é "
            "vedado pelo art. 2º-C, § 10."
        ),
        "calculo": resultado,
    }


def entrada_de_dict(dados: object) -> EntradaCalculo:
    if not isinstance(dados, dict):
        raise ErroDeEntrada("corpo: objeto JSON obrigatório")

    def lancamentos(chave: str) -> tuple[Lancamento, ...]:
        bruto = dados.get(chave, [])
        if not isinstance(bruto, list):
            raise ErroDeEntrada(f"{chave}: lista obrigatória")
        if len(bruto) > MAX_LANCAMENTOS:
            raise ErroDeEntrada(f"{chave}: no máximo {MAX_LANCAMENTOS} lançamentos")
        itens: list[Lancamento] = []
        for indice, item in enumerate(bruto):
            if not isinstance(item, dict):
                raise ErroDeEntrada(f"{chave}[{indice}]: objeto com valor e momento")
            momento_bruto = item.get("recebido_em", item.get("comandado_em", item.get("momento")))
            itens.append(
                Lancamento(
                    valor_centavos=para_centavos(item.get("valor"), f"{chave}[{indice}].valor"),
                    momento=analisar_momento(momento_bruto, f"{chave}[{indice}].momento"),
                )
            )
        return tuple(itens)

    if str(dados.get("tipo_conta", "")) not in TIPOS_CONTA:
        raise ErroDeEntrada("tipo_conta: use pessoa_natural, pj_nao_autorizada ou pj_autorizada")
    limite = dados.get("limite_personalizado")
    referencia_bruta = dados.get("referencia")
    return EntradaCalculo(
        tipo_conta=str(dados.get("tipo_conta", "")),
        saldo_anterior_centavos=para_centavos(dados.get("saldo_anterior", 0), "saldo_anterior"),
        creditos=lancamentos("creditos"),
        pagamentos=lancamentos("pagamentos"),
        referencia=(
            analisar_momento(referencia_bruta, "referencia")
            if referencia_bruta
            else datetime.now(FUSO)
        ),
        limite_personalizado_centavos=(
            para_centavos(limite, "limite_personalizado") if limite is not None else None
        ),
        adesao_antecipada=bool(dados.get("adesao_antecipada", False)),
        feriados_extras=analisar_feriados_extras(dados.get("feriados_extras")),
    )
