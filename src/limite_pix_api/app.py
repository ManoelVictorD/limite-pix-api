"""API HTTP da limite-pix-api.

Superfície pequena e auditável: regra com fonte, feriados calculados,
classificação de momento, cálculo do teto e simulação de pagamento.
Sem banco, sem dado pessoal persistido, auditoria só com contagens.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
import uuid
from collections import defaultdict, deque
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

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

logger = logging.getLogger("limite_pix_api.auditoria")

DESCRICAO = "não autorizada, obrigatório desde 01/03/2027)."


def _erro(status: int, codigo: str, mensagem: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"erro": {"codigo": codigo, "mensagem": mensagem}},
    )


def criar_app(config: Config | None = None) -> FastAPI:
    config = config or Config.do_ambiente()
    regra_dados = carregar_regra()
    frescor = carregar_frescor()

    app = FastAPI(
        title="limite-pix-api",
        description=DESCRICAO,
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
    )
    historico: dict[str, deque[float]] = defaultdict(deque)

    @app.middleware("http")
    async def protecoes(request: Request, call_next: Any) -> Any:
        inicio = time.monotonic()
        request_id = uuid.uuid4().hex
        cliente = request.client.host if request.client else "desconhecido"
        agora = time.monotonic()
        fila = historico[cliente]
        while fila and agora - fila[0] > 60:
            fila.popleft()
        if len(fila) >= config.limite_requisicoes_minuto:
            resposta = _erro(429, "limite_de_requisicoes", "Muitas requisições; tente em 1 minuto.")
            resposta.headers["Retry-After"] = "60"
            return resposta
        fila.append(agora)

        tamanho = request.headers.get("content-length")
        if tamanho and tamanho.isdigit() and int(tamanho) > config.tamanho_maximo_corpo_bytes:
            return _erro(413, "corpo_muito_grande", "Corpo acima do tamanho máximo aceito.")

        resposta = await call_next(request)
        resposta.headers["X-Request-Id"] = request_id
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Referrer-Policy"] = "no-referrer"
        resposta.headers["Cache-Control"] = "no-store"
        resposta.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        # Auditoria sem dado pessoal nem corpo: só rota, status e duração.
        logger.info(
            "auditoria rota=%s metodo=%s status=%s duracao_ms=%.1f request_id=%s",
            request.url.path,
            request.method,
            resposta.status_code,
            (time.monotonic() - inicio) * 1000,
            request_id,
        )
        return resposta

    @app.exception_handler(ErroDeEntrada)
    async def tratar_erro_entrada(_request: Request, exc: ErroDeEntrada) -> JSONResponse:
        return _erro(422, "entrada_invalida", str(exc))

    @app.exception_handler(RequestValidationError)
    async def tratar_validacao(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        return _erro(422, "entrada_invalida", "Parâmetros inválidos; confira a documentação.")

    @app.exception_handler(404)
    async def tratar_404(_request: Request, _exc: Exception) -> JSONResponse:
        return _erro(404, "nao_encontrado", "Rota não encontrada.")

    @app.exception_handler(405)
    async def tratar_405(_request: Request, _exc: Exception) -> JSONResponse:
        return _erro(405, "metodo_nao_permitido", "Método não permitido nesta rota.")

    def com_etag(request: Request, corpo: dict[str, Any]) -> JSONResponse:
        bruto = json.dumps(corpo, ensure_ascii=False, sort_keys=True).encode("utf-8")
        etag = '"' + hashlib.sha256(bruto).hexdigest()[:32] + '"'
        if request.headers.get("if-none-match") == etag:
            return JSONResponse(status_code=304, content=None, headers={"ETag": etag})
        resposta = JSONResponse(content=corpo)
        resposta.headers["ETag"] = etag
        return resposta

    @app.get("/health", tags=["operacao"])
    async def health() -> dict[str, Any]:
        return {"status": "ok", "servico": "limite-pix-api", "versao": "1.0.0"}

    @app.get("/v1/regra", tags=["regra"])
    async def regra(request: Request) -> JSONResponse:
        return com_etag(
            request,
            {
                "regra": regra_dados["regra"],
                "metodologia_resumo": regra_dados["metodologia_resumo"],
                "frescor": frescor,
            },
        )

    @app.get("/v1/fontes", tags=["regra"])
    async def fontes(request: Request) -> JSONResponse:
        return com_etag(request, {"fontes": regra_dados["fontes"], "frescor": frescor})

    @app.get("/v1/metodologia", tags=["regra"])
    async def metodologia() -> dict[str, Any]:
        return {
            "resumo": regra_dados["metodologia_resumo"],
            "modelo_declarado": [
                "Só contam recursos creditados na janela; saldo anterior fica fora do teto.",
                "Janelas sobrepostas são fundidas numa janela contínua.",
                "acumulado.",
                "O excedente libera às 6h do primeiro dia útil seguinte ao início da janela.",
                "retido.",
                "nacional e bancário.",
                "Horário sem fuso é lido como America/Sao_Paulo; a resposta sempre devolve o fuso.",
                "no núcleo.",
            ],
            "limites_da_simulacao": [
                "Não consulta conta nem Pix: calcula sobre os lançamentos informados.",
                "declarado.",
                "o teto.",
            ],
            "frescor": frescor,
        }

    @app.get("/v1/feriados", tags=["calendario"])
    async def feriados(request: Request, ano: int = 2027) -> JSONResponse:
        try:
            lista = feriados_do_ano(ano)
        except ValueError as exc:
            raise ErroDeEntrada(str(exc)) from None
        return com_etag(
            request,
            {
                "ano": ano,
                "feriados": [
                    {"data": dia.isoformat(), "nome": nome} for dia, nome in lista.items()
                ],
                "natureza": "feriados nacionais e bancários calculados por regra",
                "frescor": frescor,
            },
        )

    @app.get("/v1/janela", tags=["calendario"])
    async def janela(momento: str, feriados_extras: str = "") -> dict[str, Any]:
        extras = analisar_feriados_extras(
            [item for item in feriados_extras.split(",") if item.strip()] if feriados_extras else []
        )
        return classificacao_do_momento(analisar_momento(momento, "momento"), extras)

    async def corpo_json(request: Request) -> dict[str, Any]:
        bruto = await request.body()
        if len(bruto) > config.tamanho_maximo_corpo_bytes:
            raise ErroDeEntrada("corpo acima do tamanho máximo aceito")
        try:
            dados = json.loads(bruto.decode("utf-8")) if bruto else {}
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ErroDeEntrada("corpo: JSON inválido") from None
        if not isinstance(dados, dict):
            raise ErroDeEntrada("corpo: objeto JSON obrigatório")
        return dados

    @app.post("/v1/calcular", tags=["calculo"])
    async def post_calcular(request: Request) -> dict[str, Any]:
        entrada = entrada_de_dict(await corpo_json(request))
        resultado = calcular(entrada)
        resultado["frescor"] = frescor
        return resultado

    @app.post("/v1/simular-pagamento", tags=["calculo"])
    async def post_simular(request: Request) -> dict[str, Any]:
        dados = await corpo_json(request)
        valor = para_centavos(dados.get("valor_pagamento"), "valor_pagamento")
        entrada = entrada_de_dict(dados)
        resultado = simular_pagamento(entrada, valor)
        resultado["frescor"] = frescor
        return resultado

    return app


app = criar_app()
