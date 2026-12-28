"""Linha de comando: mesmo núcleo da API e da demo, saída JSON."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .config import Config
from .core.calculo import (
    ErroDeEntrada,
    analisar_feriados_extras,
    analisar_momento,
    calcular,
    entrada_de_dict,
    para_centavos,
    simular_pagamento,
)
from .core.calendario import classificacao_do_momento, feriados_do_ano
from .core.dados import carregar_frescor, carregar_regra


def _imprimir(dados: Any) -> None:
    print(json.dumps(dados, ensure_ascii=False, indent=2))


def _ler_entrada(caminho: str | None) -> dict[str, Any]:
    texto = sys.stdin.read() if caminho in (None, "-") else open(caminho, encoding="utf-8").read()
    try:
        dados = json.loads(texto)
    except json.JSONDecodeError:
        raise ErroDeEntrada("entrada: JSON inválido") from None
    if not isinstance(dados, dict):
        raise ErroDeEntrada("entrada: objeto JSON obrigatório")
    return dados


# ESP-10 (2026-12-28): prazo de drenagem do uvicorn ao receber
# SIGTERM ou SIGINT. O cálculo é em memória, sem banco nem fila,
# então 12 segundos terminam a requisição em andamento sem segurar
# a troca de versão do contêiner.
PRAZO_DRENAGEM_SEGUNDOS = 12


def opcoes_do_servidor(host: str, porta: int) -> dict[str, object]:
    """Opções aprovadas do uvicorn, incluindo a drenagem graciosa."""
    return {
        "host": host,
        "port": porta,
        "timeout_graceful_shutdown": PRAZO_DRENAGEM_SEGUNDOS,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="limite-pix-api",
        description="Teto de uso do dinheiro recebido à noite, no fim de semana e em feriado "
        "(Resolução BCB nº 639, de 18/12/2026).",
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    p_calcular = sub.add_parser("calcular", help="calcula disponível, retido e liberação")
    p_calcular.add_argument("--entrada", help="arquivo JSON; sem ele, lê da entrada padrão")

    p_simular = sub.add_parser("simular-pagamento", help="testa se um pagamento cabe agora")
    p_simular.add_argument("--entrada", help="arquivo JSON; sem ele, lê da entrada padrão")
    p_simular.add_argument("--valor", required=True, help="valor do pagamento em reais")

    p_janela = sub.add_parser("janela", help="classifica um momento na janela de referência")
    p_janela.add_argument("momento", help="data e hora ISO 8601")
    p_janela.add_argument(
        "--feriados-extras", default="", help="datas AAAA-MM-DD separadas por vírgula"
    )

    p_feriados = sub.add_parser("feriados", help="lista feriados nacionais e bancários do ano")
    p_feriados.add_argument("--ano", type=int, default=2027)

    sub.add_parser("regra", help="mostra a regra com fonte e frescor")
    sub.add_parser("servir", help="sobe a API HTTP (uvicorn)")

    args = parser.parse_args(argv)
    try:
        if args.comando == "calcular":
            resultado = calcular(entrada_de_dict(_ler_entrada(args.entrada)))
            resultado["frescor"] = carregar_frescor()
            _imprimir(resultado)
        elif args.comando == "simular-pagamento":
            entrada = entrada_de_dict(_ler_entrada(args.entrada))
            resultado = simular_pagamento(entrada, para_centavos(args.valor, "valor"))
            resultado["frescor"] = carregar_frescor()
            _imprimir(resultado)
        elif args.comando == "janela":
            extras = analisar_feriados_extras(
                [item for item in args.feriados_extras.split(",") if item.strip()]
            )
            _imprimir(classificacao_do_momento(analisar_momento(args.momento, "momento"), extras))
        elif args.comando == "feriados":
            _imprimir(
                {
                    "ano": args.ano,
                    "feriados": [
                        {"data": dia.isoformat(), "nome": nome}
                        for dia, nome in feriados_do_ano(args.ano).items()
                    ],
                }
            )
        elif args.comando == "regra":
            dados = carregar_regra()
            _imprimir(
                {"regra": dados["regra"], "fontes": dados["fontes"], "frescor": carregar_frescor()}
            )
        elif args.comando == "servir":
            import uvicorn

            config = Config.do_ambiente()
            uvicorn.run("limite_pix_api.app:app", **opcoes_do_servidor(config.host, config.porta))
    except ErroDeEntrada as exc:
        print(
            json.dumps({"erro": {"codigo": "entrada_invalida", "mensagem": str(exc)}}),
            file=sys.stderr,
        )
        return 2
    except ValueError as exc:
        print(
            json.dumps({"erro": {"codigo": "entrada_invalida", "mensagem": str(exc)}}),
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
