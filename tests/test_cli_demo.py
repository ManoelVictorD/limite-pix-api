import json
import subprocess
from pathlib import Path

from limite_pix_api.cli import main
from limite_pix_api.core.calculo import calcular, entrada_de_dict

RAIZ = Path(__file__).resolve().parents[1]
CORPO = {
    "tipo_conta": "pj_nao_autorizada",
    "saldo_anterior": 5000,
    "creditos": [
        {"valor": 30000, "recebido_em": "2027-03-06T15:00:00"},
        {"valor": 15000, "recebido_em": "2027-03-07T11:00:00"},
    ],
    "pagamentos": [{"valor": 20000, "comandado_em": "2027-03-07T12:00:00"}],
    "referencia": "2027-03-07T18:00:00",
}


def test_cli_calcular(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    entrada = tmp_path / "entrada.json"
    entrada.write_text(json.dumps(CORPO), encoding="utf-8")
    assert main(["calcular", "--entrada", str(entrada)]) == 0
    saida = json.loads(capsys.readouterr().out)
    assert saida["retido_centavos"] == 1_500_000


def test_cli_janela_feriados_regra(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["janela", "2027-03-05T21:00:00"]) == 0
    assert json.loads(capsys.readouterr().out)["em_janela_de_referencia"] is True
    assert main(["feriados", "--ano", "2027"]) == 0
    assert len(json.loads(capsys.readouterr().out)["feriados"]) == 13
    assert main(["regra"]) == 0
    assert json.loads(capsys.readouterr().out)["regra"]["obrigatorio_desde"] == "2027-03-01"


def test_cli_erro_de_entrada(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    entrada = tmp_path / "ruim.json"
    entrada.write_text('{"tipo_conta": "x"}', encoding="utf-8")
    assert main(["calcular", "--entrada", str(entrada)]) == 2
    assert "entrada_invalida" in capsys.readouterr().err


def test_demo_mesmo_resultado_que_api() -> None:
    """Contrato: o núcleo da demo (Node) bate com o núcleo Python."""
    roteiro = """
const { calcular } = require(process.argv[1]);
const ms = (t) => Date.parse(t + ":00Z") - 0;
const entrada = {
  tipoConta: "pj_nao_autorizada", saldoAnterior: 500000,
  creditos: [{ valor: 3000000, momento: ms("2027-03-06T15:00") },
             { valor: 1500000, momento: ms("2027-03-07T11:00") }],
  pagamentos: [{ valor: 2000000, momento: ms("2027-03-07T12:00") }],
  referencia: ms("2027-03-07T18:00"), adesaoAntecipada: false,
};
const r = calcular(entrada);
console.log(JSON.stringify({ disponivel: r.disponivel, retido: r.retido,
  liberacao: new Date(r.proximaLiberacao).toISOString() }));
"""
    processo = subprocess.run(
        ["node", "-e", roteiro, str(RAIZ / "demo" / "app.js")],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert processo.returncode == 0, processo.stderr
    demo = json.loads(processo.stdout)
    api = calcular(entrada_de_dict(CORPO))
    assert demo["disponivel"] == api["disponivel_agora_centavos"]
    assert demo["retido"] == api["retido_centavos"]
    assert demo["liberacao"].startswith("2027-03-08T06:00")


def test_demo_sem_innerhtml_nem_travessao() -> None:
    for nome in ("index.html", "app.js", "styles.css"):
        texto = (RAIZ / "demo" / nome).read_text(encoding="utf-8")
        assert "innerHTML" not in texto, nome
        assert chr(8212) not in texto, nome
    html = (RAIZ / "demo" / "index.html").read_text(encoding="utf-8")
    assert 'lang="pt-BR"' in html
    assert "Resolução BCB nº 639" in html


def test_snapshot_contrato() -> None:
    esperado = json.loads(
        (RAIZ / "tests" / "snapshots" / "calculo-loja.json").read_text(encoding="utf-8")
    )
    resultado = calcular(entrada_de_dict(CORPO))
    for chave, valor in esperado.items():
        assert resultado[chave] == valor, chave
