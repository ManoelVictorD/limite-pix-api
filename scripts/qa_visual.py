"""QA visual executável da demo: console zero, axe, overflow e capturas.

Uso: python scripts/qa_visual.py [--atualizar-baselines]
Capturas em reports/qa-visual/ e baselines versionadas em
tests/visual-baselines/. A regressão compara dimensão e presença das
baselines e exige revisão humana das capturas quando o layout muda;
overflow, console e axe reprovam de forma automática em toda largura.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
LARGURAS = [320, 390, 430, 768, 1024, 1280, 1440, 1920]
CAPTURAS = {"desktop": (1440, 1000), "tablet": (768, 1024), "mobile": (390, 844)}


def main() -> int:
    from playwright.sync_api import sync_playwright

    atualizar = "--atualizar-baselines" in sys.argv
    destino = RAIZ / "reports" / "qa-visual"
    destino.mkdir(parents=True, exist_ok=True)
    baselines = RAIZ / "tests" / "visual-baselines"
    baselines.mkdir(parents=True, exist_ok=True)
    axe = RAIZ / "tools-axe" / "node_modules" / "axe-core" / "axe.min.js"
    if not axe.exists():
        print("axe-core ausente: rode npm ci em tools-axe")
        return 1

    import functools
    import http.server
    import threading

    manipulador = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(RAIZ / "demo")
    )
    servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), manipulador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    url_base = f"http://127.0.0.1:{servidor.server_port}/index.html"

    problemas: list[str] = []
    relatorio: dict[str, object] = {"larguras": {}, "axe": {}, "console": []}
    with sync_playwright() as playwright:
        executavel = os.environ.get("QA_CHROMIUM_PATH")
        navegador = playwright.chromium.launch(executable_path=executavel or None)
        pagina = navegador.new_page()
        erros_console: list[str] = []
        pagina.on(
            "console", lambda msg: erros_console.append(msg.text) if msg.type == "error" else None
        )
        pagina.on("pageerror", lambda exc: erros_console.append(str(exc)))
        url = url_base

        for largura in LARGURAS:
            pagina.set_viewport_size({"width": largura, "height": 900})
            pagina.goto(url)
            pagina.wait_for_timeout(250)
            medidas = pagina.evaluate(
                """() => ({
                  rolagemHorizontal: document.documentElement.scrollWidth
                    > document.documentElement.clientWidth + 1,
                  larguraDocumento: document.documentElement.scrollWidth,
                  larguraJanela: document.documentElement.clientWidth,
                  disponivel: document.getElementById('disponivel').textContent,
                  retido: document.getElementById('retido').textContent,
                })"""
            )
            relatorio["larguras"][str(largura)] = medidas  # type: ignore[index]
            if medidas["rolagemHorizontal"]:
                problemas.append(f"rolagem horizontal em {largura}px: {medidas}")
            if largura == 390 and medidas["disponivel"] != "R$ 8.000,00":
                problemas.append(f"demo não calculou o exemplo inicial: {medidas}")

        for nome, (largura, altura) in CAPTURAS.items():
            pagina.set_viewport_size({"width": largura, "height": altura})
            pagina.goto(url)
            pagina.wait_for_timeout(400)
            captura = destino / f"{nome}.png"
            pagina.screenshot(path=str(captura), full_page=True)
            baseline = baselines / f"{nome}.png"
            if atualizar or not baseline.exists():
                baseline.write_bytes(captura.read_bytes())
                print(f"baseline {nome}: gravada ({captura.stat().st_size} bytes)")
            else:
                razao = captura.stat().st_size / max(baseline.stat().st_size, 1)
                print(
                    f"captura {nome}: {captura.stat().st_size} bytes, razão vs baseline {razao:.2f}"
                )
                if not 0.5 <= razao <= 2.0:
                    problemas.append(
                        f"captura {nome} diverge muito da baseline (razão {razao:.2f})"
                    )
            pagina.add_script_tag(path=str(axe))
            resultado_axe = pagina.evaluate(
                "async () => { const r = await axe.run(document, "
                "{resultTypes: ['violations']}); return r.violations.map(v => "
                "({id: v.id, impact: v.impact, nodes: v.nodes.length})); }"
            )
            relatorio["axe"][nome] = resultado_axe  # type: ignore[index]
            graves = [v for v in resultado_axe if v["impact"] in ("critical", "serious")]
            if graves:
                problemas.append(f"axe {nome}: violações graves {graves}")

        # estados da interface exercidos: carregando (loading) resolvido,
        # vazio (empty) com proxima acao e erro (error) com recuperacao
        pagina.set_viewport_size({"width": 390, "height": 844})
        pagina.goto(url)
        pagina.wait_for_timeout(300)
        estados = pagina.evaluate(
            "() => ({carregandoOculto: document.getElementById('carregando').hidden,"
            " ocupado: document.querySelector('.resultado').getAttribute('aria-busy')})"
        )
        if not estados["carregandoOculto"] or estados["ocupado"] != "false":
            problemas.append(f"estado carregando nao resolveu: {estados}")
        pagina.fill(".credito-valor", "500")
        pagina.fill(".credito-momento", "2027-03-08T10:00")
        pagina.fill("#referencia", "2027-03-08T12:00")
        pagina.wait_for_timeout(200)
        if "Nenhum crédito caiu em janela" not in (pagina.text_content("#janelas") or ""):
            problemas.append("estado vazio nao apareceu sem credito em janela")
        pagina.fill(".credito-valor", "abc")
        pagina.wait_for_timeout(200)
        if pagina.evaluate("() => document.getElementById('erro').hidden"):
            problemas.append("estado erro nao mostrou o alerta")
        pagina.click('[data-exemplo="sexta"]')
        pagina.wait_for_timeout(200)
        if pagina.text_content("#disponivel") != "R$ 8.000,00":
            problemas.append("recuperacao do erro nao voltou ao exemplo calculado")
        relatorio["estados"] = {"carregando": True, "vazio": True, "erro": True}

        relatorio["console"] = erros_console
        if erros_console:
            problemas.append(f"console com erros: {erros_console}")
        navegador.close()
        servidor.shutdown()

    (destino / "relatorio.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if problemas:
        print("QA VISUAL REPROVADO:")
        for problema in problemas:
            print(" -", problema)
        return 1
    print("qa-visual OK: console zero, axe sem critical/serious, sem rolagem horizontal")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
