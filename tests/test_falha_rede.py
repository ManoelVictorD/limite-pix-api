"""Injecao de falha de rede (fault injection) contra a API real.

Um proxy local com toxics fica entre o cliente e o servidor uvicorn de
verdade (mesmo padrao toxiproxy dos demais repos, so biblioteca padrao
mais o uvicorn que ja e dependencia do projeto) e simula latencia,
corte de conexao e timeout. O comportamento esperado do cliente e
retry com limite e degradacao visivel: ou a resposta chega dentro das
tentativas, ou sobe FalhaDeRedeError nomeando quantas tentativas foram
feitas. Nunca espera infinita, nunca sucesso inventado.
"""

import http.client
import json
import socket
import threading
import time
import urllib.error
import urllib.request

import pytest
import uvicorn

from limite_pix_api.app import criar_app
from limite_pix_api.config import Config

CORPO_CALCULO = {
    "tipo_conta": "pessoa_natural",
    "saldo_anterior": 1000,
    "creditos": [{"valor": 10000, "recebido_em": "2027-03-05T21:00:00"}],
    "pagamentos": [],
    "referencia": "2027-03-06T10:00:00",
}


class FalhaDeRedeError(RuntimeError):
    """Degradacao visivel: as tentativas acabaram sem resposta da API."""


class ProxyComToxics:
    """Relay HTTP local com toxic de latencia, corte e timeout."""

    def __init__(self, porta_destino: int) -> None:
        self.porta_destino = porta_destino
        self.modo = "ok"  # ok | latencia | corte | timeout
        self.cortes_restantes = 0
        self.atraso_s = 0.0
        self.conexoes = 0
        self._ouvinte = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._ouvinte.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._ouvinte.bind(("127.0.0.1", 0))
        self._ouvinte.listen(16)
        self.porta = self._ouvinte.getsockname()[1]
        self._fio = threading.Thread(target=self._aceitar, daemon=True)

    def iniciar(self) -> None:
        self._fio.start()

    def fechar(self) -> None:
        self._ouvinte.close()

    def armar(self, modo: str, *, cortes: int = 0, atraso_s: float = 0.0) -> None:
        self.modo = modo
        self.cortes_restantes = cortes
        self.atraso_s = atraso_s
        self.conexoes = 0

    def _aceitar(self) -> None:
        while True:
            try:
                conexao, _ = self._ouvinte.accept()
            except OSError:
                return
            threading.Thread(target=self._atender, args=(conexao,), daemon=True).start()

    def _atender(self, conexao: socket.socket) -> None:
        self.conexoes += 1
        try:
            if self.modo == "corte" and self.cortes_restantes > 0:
                self.cortes_restantes -= 1
                return  # fecha sem responder: corte de conexao
            if self.modo in ("latencia", "timeout") and self.atraso_s:
                time.sleep(self.atraso_s)
            metodo, caminho, corpo, cabecalhos = self._ler_requisicao(conexao)
            destino = http.client.HTTPConnection("127.0.0.1", self.porta_destino, timeout=5)
            destino.request(metodo, caminho, body=corpo, headers=cabecalhos)
            resposta = destino.getresponse()
            dados = resposta.read()
            destino.close()
            linhas = [f"HTTP/1.1 {resposta.status} {resposta.reason}"]
            for nome, valor in resposta.getheaders():
                if nome.lower() not in ("transfer-encoding", "connection", "content-length"):
                    linhas.append(f"{nome}: {valor}")
            linhas.append(f"Content-Length: {len(dados)}")
            linhas.append("Connection: close")
            conexao.sendall(("\r\n".join(linhas) + "\r\n\r\n").encode() + dados)
        except (OSError, http.client.HTTPException):
            pass  # cliente desistiu (timeout) ou cortou: nada a entregar
        finally:
            conexao.close()

    @staticmethod
    def _ler_requisicao(conexao: socket.socket) -> tuple[str, str, bytes, dict[str, str]]:
        bruto = b""
        while b"\r\n\r\n" not in bruto:
            pedaco = conexao.recv(65536)
            if not pedaco:
                raise ConnectionResetError("cliente fechou antes da requisicao")
            bruto += pedaco
        cabeca, _, resto = bruto.partition(b"\r\n\r\n")
        linhas = cabeca.decode("iso-8859-1").split("\r\n")
        metodo, caminho, _ = linhas[0].split(" ", 2)
        cabecalhos = {}
        for linha in linhas[1:]:
            nome, _, valor = linha.partition(":")
            cabecalhos[nome.strip()] = valor.strip()
        tamanho = int(cabecalhos.get("Content-Length", "0"))
        corpo = resto
        while len(corpo) < tamanho:
            corpo += conexao.recv(65536)
        cabecalhos.pop("Host", None)
        cabecalhos.pop("Connection", None)
        return metodo, caminho, corpo[:tamanho], cabecalhos


@pytest.fixture(scope="module")
def proxy() -> ProxyComToxics:
    servidor = uvicorn.Server(
        uvicorn.Config(
            criar_app(Config(limite_requisicoes_minuto=1000)),
            host="127.0.0.1",
            port=0,
            log_level="warning",
        )
    )
    fio = threading.Thread(target=servidor.run, daemon=True)
    fio.start()
    limite = time.time() + 10
    while not servidor.started:
        if time.time() > limite:
            raise RuntimeError("uvicorn nao subiu para o teste de falha de rede")
        time.sleep(0.02)
    porta_api = servidor.servers[0].sockets[0].getsockname()[1]
    relay = ProxyComToxics(porta_api)
    relay.iniciar()
    yield relay
    relay.fechar()
    servidor.should_exit = True
    fio.join(timeout=5)


def chamar_com_retry(
    proxy: ProxyComToxics,
    metodo: str,
    caminho: str,
    corpo: dict | None = None,
    *,
    tentativas: int = 3,
    timeout_s: float = 2.0,
) -> tuple[int, dict]:
    """Retry com limite e backoff curto; esgotou, degradacao visivel."""
    dados = json.dumps(corpo).encode() if corpo is not None else None
    ultimo: Exception | None = None
    for tentativa in range(1, tentativas + 1):
        requisicao = urllib.request.Request(  # noqa: S310 - URL local do proprio teste
            f"http://127.0.0.1:{proxy.porta}{caminho}",
            data=dados,
            method=metodo,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(requisicao, timeout=timeout_s) as resposta:  # noqa: S310
                return resposta.status, json.loads(resposta.read())
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as exc:
            ultimo = exc
            if tentativa < tentativas:
                time.sleep(0.05 * tentativa)
    raise FalhaDeRedeError(
        f"degradacao visivel: API sem resposta apos {tentativas} tentativas "
        f"({type(ultimo).__name__})"
    )


def test_corte_de_conexao_recupera_com_retry_limitado(proxy: ProxyComToxics) -> None:
    proxy.armar("corte", cortes=2)
    status, corpo = chamar_com_retry(proxy, "GET", "/health", tentativas=3)
    assert status == 200
    assert corpo["status"] == "ok"
    assert proxy.conexoes == 3  # 2 cortes + 1 sucesso, sem tentativa extra


def test_latencia_dentro_do_timeout_responde_e_fora_degrada(proxy: ProxyComToxics) -> None:
    proxy.armar("latencia", atraso_s=0.35)
    inicio = time.monotonic()
    status, corpo = chamar_com_retry(proxy, "GET", "/health", tentativas=1, timeout_s=2.0)
    assert status == 200 and corpo["status"] == "ok"
    assert time.monotonic() - inicio >= 0.35  # a latencia injetada foi real

    with pytest.raises(FalhaDeRedeError, match="apos 2 tentativas"):
        chamar_com_retry(proxy, "GET", "/health", tentativas=2, timeout_s=0.1)


def test_timeout_total_nao_espera_o_servidor(proxy: ProxyComToxics) -> None:
    proxy.armar("timeout", atraso_s=1.5)
    inicio = time.monotonic()
    with pytest.raises(FalhaDeRedeError, match="degradacao visivel"):
        chamar_com_retry(proxy, "GET", "/v1/regra", tentativas=2, timeout_s=0.2)
    # 2 tentativas de 0,2 s + backoff: desiste muito antes dos 1,5 s do toxic.
    assert time.monotonic() - inicio < 1.2


def test_calculo_apos_corte_devolve_o_mesmo_resultado(proxy: ProxyComToxics) -> None:
    proxy.armar("ok")
    _, direto = chamar_com_retry(proxy, "POST", "/v1/calcular", CORPO_CALCULO, tentativas=1)
    proxy.armar("corte", cortes=1)
    status, apos_corte = chamar_com_retry(
        proxy, "POST", "/v1/calcular", CORPO_CALCULO, tentativas=3
    )
    assert status == 200
    # Calculo puro: repetir apos o corte nao muda nem duplica nada.
    assert apos_corte == direto
    assert apos_corte["retido_centavos"] == 300000
