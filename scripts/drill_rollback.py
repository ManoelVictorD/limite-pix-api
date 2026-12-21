"""Drill de rollback exercitado (ESP-10).

Sobe o artefato real do GitHub Pages (demo/, o mesmo que o pages.yml
publica) num servidor local descartável, injeta uma versão
defeituosa, confirma que o health-check (o mesmo critério do
uptime.yml: título esperado e security.txt 200) reprova, executa o
rollback republicando o artefato anterior por troca atômica de
ponteiro e mede o RTO em segundos, da detecção até a página saudável
de novo. Uso: python scripts/drill_rollback.py
"""

import http.server
import os
import shutil
import sys
import tempfile
import threading
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

MARCADOR = "quanto do Pix da noite"
RAIZ_REPO = Path(__file__).resolve().parent.parent


def log(mensagem: str) -> None:
    print(f"[{datetime.now(UTC).isoformat()}] {mensagem}", flush=True)


class Manipulador(http.server.BaseHTTPRequestHandler):
    atual: Path

    def do_GET(self) -> None:  # noqa: N802 - nome exigido pela stdlib
        relativo = "index.html" if self.path == "/" else self.path.split("?")[0].lstrip("/")
        caminho = (self.atual / relativo).resolve()
        if not str(caminho).startswith(str(self.atual.resolve())) or not caminho.is_file():
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"nao encontrado")
            return
        corpo = caminho.read_bytes()
        self.send_response(200)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, format: str, *args: object) -> None:
        pass


def main() -> int:
    raiz = Path(tempfile.mkdtemp(prefix="drill-rollback-"))
    anterior = raiz / "versao-anterior"
    defeituosa = raiz / "versao-defeituosa"
    atual = raiz / "atual"
    shutil.copytree(RAIZ_REPO / "demo", anterior)
    shutil.copytree(anterior, defeituosa)
    # Falha injetada: deploy que publica a página sem o título
    # esperado, o defeito que o health-check horário existe para pegar.
    indice = defeituosa / "index.html"
    indice.write_text(
        indice.read_text(encoding="utf-8").replace(MARCADOR, "VERSAO DEFEITUOSA DO DRILL"),
        encoding="utf-8",
    )

    def publicar(destino: Path) -> None:
        temporario = raiz / "atual-novo"
        temporario.unlink(missing_ok=True)
        temporario.symlink_to(destino)
        os.replace(temporario, atual)  # troca atômica, como republicar o artefato anterior

    Manipulador.atual = atual
    servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{servidor.server_address[1]}"

    def saude() -> bool:
        try:
            with urllib.request.urlopen(f"{base}/", timeout=5) as resposta:  # noqa: S310
                corpo = resposta.read().decode("utf-8", "replace")
                pagina_ok = resposta.status == 200 and MARCADOR in corpo
            with urllib.request.urlopen(  # noqa: S310
                f"{base}/.well-known/security.txt", timeout=5
            ) as resposta:
                return pagina_ok and resposta.status == 200
        except OSError:
            return False

    try:
        inicio = time.monotonic()
        publicar(anterior)
        if not saude():
            raise RuntimeError("versao anterior nao ficou saudavel no deploy inicial")
        log("deploy da versao anterior: saudavel (titulo esperado e security.txt 200)")

        publicar(defeituosa)
        deteccao = time.monotonic()
        if saude():
            raise RuntimeError("health-check NAO reprovou a versao defeituosa")
        log("falha injetada detectada: health-check reprovou a versao defeituosa")

        publicar(anterior)  # rollback: republicar o artefato anterior
        saudavel = False
        while time.monotonic() - deteccao < 30:
            if saude():
                saudavel = True
                break
            time.sleep(0.05)
        if not saudavel:
            raise RuntimeError("rollback nao restaurou a saude em 30s")
        rto = time.monotonic() - deteccao
        total = time.monotonic() - inicio
        log("rollback concluido: pagina saudavel de novo")
        print(f"RTO_SEGUNDOS: {rto:.3f}")
        print(f"TEMPO_TOTAL_SEGUNDOS: {total:.3f}")
        print("RESULTADO: PASSA")
        return 0
    except RuntimeError as erro:
        print(f"RESULTADO: FALHA - {erro}", file=sys.stderr)
        return 1
    finally:
        servidor.shutdown()
        shutil.rmtree(raiz, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
