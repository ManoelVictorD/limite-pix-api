"""Contrato de dados da regra: forma, volume e dominio dos JSON versionados.

Equivalente executavel e sem dependencia nova de um contrato de dados
(estilo great_expectations): cada expectativa reprova alto no CI, com
relatorio em reports/contrato-dados.json. Cobre data/regra-639.json e
data/frescor.json: campos obrigatorios, tipos, tetos em centavos
positivos e coerentes entre si, datas ISO, fontes com data de fonte e
de conferencia, validade de frescor entre 1 e 90 dias.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _data_iso(valor: object) -> bool:
    if not isinstance(valor, str):
        return False
    try:
        date.fromisoformat(valor)
    except ValueError:
        return False
    return True


def validar(raiz: Path = RAIZ) -> list[str]:
    """Devolve a lista de violacoes do contrato de dados (vazia = passa)."""
    problemas: list[str] = []
    regra = json.loads((raiz / "data" / "regra-639.json").read_text(encoding="utf-8"))
    frescor = json.loads((raiz / "data" / "frescor.json").read_text(encoding="utf-8"))

    for campo in ("atualizado_em", "fontes", "regra", "versao_dados"):
        if campo not in regra:
            problemas.append(f"regra-639.json sem campo obrigatorio: {campo}")
    if not _data_iso(regra.get("atualizado_em")):
        problemas.append("regra-639.json: atualizado_em nao e data ISO")

    fontes = regra.get("fontes")
    if not isinstance(fontes, list) or not 1 <= len(fontes) <= 20:
        problemas.append("regra-639.json: fontes fora do volume esperado (1 a 20)")
        fontes = []
    for fonte in fontes:
        if not isinstance(fonte, dict):
            problemas.append("regra-639.json: fonte que nao e objeto")
            continue
        for campo in ("id", "nome", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                problemas.append(f"fonte {fonte.get('id', '?')} sem {campo}")
        for campo in ("data_fonte", "data_conferencia"):
            if fonte.get(campo) and not _data_iso(fonte[campo]):
                problemas.append(f"fonte {fonte.get('id', '?')}: {campo} nao e data ISO")

    tetos = regra.get("regra", {})
    natural = tetos.get("teto_pessoa_natural_centavos")
    pj = tetos.get("teto_pj_nao_autorizada_centavos")
    for nome, valor in (("pessoa natural", natural), ("pj nao autorizada", pj)):
        if not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0:
            problemas.append(f"teto {nome} nao e inteiro positivo em centavos: {valor!r}")
    if isinstance(natural, int) and isinstance(pj, int) and pj <= natural:
        problemas.append("teto pj deveria ser maior que o de pessoa natural")
    for campo in ("obrigatorio_desde",):
        if tetos.get(campo) and not _data_iso(tetos[campo]):
            problemas.append(f"regra.{campo} nao e data ISO")

    if not _data_iso(frescor.get("atualizado_em")):
        problemas.append("frescor.json: atualizado_em nao e data ISO")
    validade = frescor.get("validade_dias")
    if not isinstance(validade, int) or not 1 <= validade <= 90:
        problemas.append(f"frescor.json: validade_dias fora de 1 a 90: {validade!r}")
    if not frescor.get("fonte"):
        problemas.append("frescor.json sem fonte declarada")
    return problemas


def main() -> int:
    problemas = validar()
    destino = RAIZ / "reports"
    destino.mkdir(parents=True, exist_ok=True)
    relatorio = {"contrato_de_dados": "limite-pix-api", "violacoes": problemas}
    (destino / "contrato-dados.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if problemas:
        print("CONTRATO DE DADOS REPROVADO:")
        for problema in problemas:
            print(" -", problema)
        return 1
    print("contrato de dados OK: forma, volume e dominio dos JSON da regra")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
