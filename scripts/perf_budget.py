"""Orçamento de performance executável: demo leve e núcleo rápido."""

import gzip
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from limite_pix_api.core.calculo import calcular, entrada_de_dict  # noqa: E402

LIMITE_DEMO_GZIP = 60_000
LIMITE_NUCLEO_MS = 50.0


def main() -> int:
    total = 0
    for nome in ("index.html", "styles.css", "app.js"):
        bruto = (RAIZ / "demo" / nome).read_bytes()
        comprimido = len(gzip.compress(bruto))
        total += comprimido
        print(f"demo {nome}: {len(bruto)} bytes, gzip {comprimido}")
    print(f"demo total gzip: {total} (limite {LIMITE_DEMO_GZIP})")
    entrada = entrada_de_dict(
        {
            "tipo_conta": "pessoa_natural",
            "saldo_anterior": 1000,
            "creditos": [{"valor": 100, "recebido_em": "2027-03-05T21:00:00"}] * 50,
            "pagamentos": [],
            "referencia": "2027-03-06T10:00:00",
        }
    )
    amostras = []
    for _ in range(200):
        inicio = time.perf_counter()
        calcular(entrada)
        amostras.append((time.perf_counter() - inicio) * 1000)
    amostras.sort()
    p95 = amostras[int(len(amostras) * 0.95)]
    print(f"núcleo p95: {p95:.3f} ms (limite {LIMITE_NUCLEO_MS} ms)")
    ok = total <= LIMITE_DEMO_GZIP and p95 <= LIMITE_NUCLEO_MS
    print("performance OK" if ok else "performance FORA DO ORÇAMENTO")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
