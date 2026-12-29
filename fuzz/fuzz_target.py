"""Fuzz do parser de entrada: lixo nunca vira exceção fora do contrato."""

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from limite_pix_api.core.calculo import ErroDeEntrada, calcular, entrada_de_dict  # noqa: E402


def exercitar(dados: object) -> None:
    try:
        calcular(entrada_de_dict(dados))
    except ErroDeEntrada:
        # Recusa prevista de entrada invalida: e o comportamento sob
        # teste do fuzz, nao uma falha escondida (ESP-17, 2026-12-29).
        pass


def main() -> int:
    rng = random.Random(639)
    valores = [None, True, 0, -1, 1.5, "abc", "10000,50", [], {}, "2027-03-05T21:00:00", 10**20]
    for _ in range(3000):
        corpo = {
            "tipo_conta": rng.choice(["pessoa_natural", "pj_nao_autorizada", "x", None]),
            "saldo_anterior": rng.choice(valores),
            "creditos": [
                {"valor": rng.choice(valores), "recebido_em": rng.choice(valores)}
                for _ in range(rng.randint(0, 4))
            ],
            "pagamentos": [],
            "referencia": rng.choice(valores),
            "feriados_extras": rng.choice([[], ["2027-03-03"], ["x"], None]),
        }
        exercitar(corpo)
        exercitar(json.loads(json.dumps(corpo, default=str)))
    print("fuzz OK: 6000 entradas, nenhuma exceção fora do contrato")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
