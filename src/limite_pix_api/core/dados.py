"""Carregamento e validação dos dados da regra e do frescor.

Dado sem fonte, sem data de conferência ou com teto divergente do núcleo
reprova na carga: a API não sobe com dado que não dá para auditar.
"""

from __future__ import annotations

import json
import os
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from .calculo import TETO_PESSOA_NATURAL_CENTAVOS, TETO_PJ_NAO_AUTORIZADA_CENTAVOS


def diretorio_dados() -> Path:
    configurado = os.environ.get("LIMITE_PIX_DADOS")
    if configurado:
        return Path(configurado)
    # src/limite_pix_api/core/dados.py -> raiz do repositório
    return Path(__file__).resolve().parents[3] / "data"


def _ler_json(nome: str) -> dict[str, Any]:
    caminho = diretorio_dados() / nome
    with caminho.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, dict):
        raise ValueError(f"{nome}: objeto JSON obrigatório")
    return dados


def carregar_regra() -> dict[str, Any]:
    dados = _ler_json("regra-639.json")
    regra = dados.get("regra")
    if not isinstance(regra, dict):
        raise ValueError("regra-639.json: bloco regra obrigatório")
    if regra.get("teto_pessoa_natural_centavos") != TETO_PESSOA_NATURAL_CENTAVOS:
        raise ValueError("regra-639.json: teto de pessoa natural diverge do núcleo")
    if regra.get("teto_pj_nao_autorizada_centavos") != TETO_PJ_NAO_AUTORIZADA_CENTAVOS:
        raise ValueError("regra-639.json: teto de PJ não autorizada diverge do núcleo")
    if regra.get("obrigatorio_desde") != "2027-03-01":
        raise ValueError("regra-639.json: obrigatoriedade deve ser 2027-03-01")
    fontes = dados.get("fontes")
    if not isinstance(fontes, list) or not fontes:
        raise ValueError("regra-639.json: fontes obrigatórias")
    for fonte in fontes:
        for campo in ("id", "nome", "assunto", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                raise ValueError(f"regra-639.json: fonte sem {campo}")
        date.fromisoformat(str(fonte["data_fonte"]))
        date.fromisoformat(str(fonte["data_conferencia"]))
    return dados


def carregar_frescor() -> dict[str, Any]:
    dados = _ler_json("frescor.json")
    atualizado = date.fromisoformat(str(dados["atualizado_em"]))
    validade = int(dados["validade_dias"])
    if validade <= 0:
        raise ValueError("frescor.json: validade_dias positiva obrigatória")
    dados["valido_ate"] = (atualizado + timedelta(days=validade)).isoformat()
    return dados


def frescor_vencido(hoje: date | None = None) -> bool:
    frescor = carregar_frescor()
    return (hoje or date.today()) > date.fromisoformat(str(frescor["valido_ate"]))
