"use strict";
/* Núcleo espelhado da API (mesma regra, mesmo resultado) + interface.
   Horários são de parede em America/Sao_Paulo; a aritmética usa UTC
   interno só para não depender do fuso do aparelho de quem abre. */

const DIA_MS = 86400000;
const TETOS = { pessoa_natural: 700000, pj_nao_autorizada: 3000000, pj_autorizada: null };

function pascoa(ano) {
  const a = ano % 19, b = Math.floor(ano / 100), c = ano % 100;
  const d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25);
  const g = Math.floor((b - f + 1) / 3);
  const h = (19 * a + b - d - g + 15) % 30;
  const i = Math.floor(c / 4), k = c % 4;
  const l = (32 + 2 * e + 2 * i - h - k) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const mes = Math.floor((h + l - 7 * m + 114) / 31);
  const dia = ((h + l - 7 * m + 114) % 31) + 1;
  return Date.UTC(ano, mes - 1, dia);
}

function feriadosDoAno(ano) {
  const fixos = [[0,1],[3,21],[4,1],[8,7],[9,12],[10,2],[10,15],[10,20],[11,25]];
  const conjunto = new Set(fixos.map(([mes, dia]) => Date.UTC(ano, mes, dia)));
  const p = pascoa(ano);
  conjunto.add(p - 48 * DIA_MS);
  conjunto.add(p - 47 * DIA_MS);
  conjunto.add(p - 2 * DIA_MS);
  conjunto.add(p + 60 * DIA_MS);
  return conjunto;
}

function ehFeriado(diaMs, extras) {
  const ano = new Date(diaMs).getUTCFullYear();
  return feriadosDoAno(ano).has(diaMs) || extras.has(diaMs);
}
function ehDiaUtil(diaMs, extras) {
  const semana = new Date(diaMs).getUTCDay();
  return semana >= 1 && semana <= 5 && !ehFeriado(diaMs, extras);
}
function proximoDiaUtil(diaMs, extras) {
  let candidato = diaMs + DIA_MS;
  while (!ehDiaUtil(candidato, extras)) candidato += DIA_MS;
  return candidato;
}

function janelaDoMomento(momentoMs, extras) {
  const dia = Math.floor(momentoMs / DIA_MS) * DIA_MS;
  const intervalos = [];
  for (let desloc = -10; desloc <= 10; desloc += 1) {
    const d = dia + desloc * DIA_MS;
    intervalos.push([d + 20 * 3600000, d + DIA_MS + 6 * 3600000, "noturno"]);
    if (new Date(d).getUTCDay() === 6) intervalos.push([d, d + 2 * DIA_MS, "fim_de_semana"]);
    if (ehFeriado(d, extras)) intervalos.push([d, d + DIA_MS, "feriado"]);
  }
  intervalos.sort((x, y) => x[0] - y[0]);
  const fundidas = [];
  for (const [inicio, fim, tipo] of intervalos) {
    const atual = fundidas[fundidas.length - 1];
    if (atual && inicio <= atual.fim) {
      atual.fim = Math.max(atual.fim, fim);
      if (!atual.tipos.includes(tipo)) atual.tipos.push(tipo);
    } else {
      fundidas.push({ inicio, fim, tipos: [tipo] });
    }
  }
  for (const janela of fundidas) {
    if (janela.inicio <= momentoMs && momentoMs < janela.fim) {
      const diaInicio = Math.floor(janela.inicio / DIA_MS) * DIA_MS;
      let liberacao = proximoDiaUtil(diaInicio, extras) + 6 * 3600000;
      if (liberacao < janela.fim) liberacao = janela.fim;
      const ordem = ["noturno", "fim_de_semana", "feriado"];
      return { inicio: janela.inicio, fim: janela.fim, liberacao,
               tipos: ordem.filter((t) => janela.tipos.includes(t)) };
    }
  }
  return null;
}

function vigencia(referenciaMs, adesao) {
  const dia = Math.floor(referenciaMs / DIA_MS) * DIA_MS;
  if (dia >= Date.UTC(2027, 2, 1)) return { estado: "obrigatorio", vale: true,
    texto: "Regra obrigatória desde 01/03/2027 (Resolução BCB nº 639, art. 3º, II)." };
  if (dia >= Date.UTC(2027, 0, 1) && adesao) return { estado: "adesao_antecipada", vale: true,
    texto: "Adoção antecipada declarada, facultada de 01/01/2027 a 28/02/2027 (art. 2º, II)." };
  if (dia >= Date.UTC(2027, 0, 1)) return { estado: "informacao_e_adesao", vale: false,
    texto: "De 01/01/2027 a 28/02/2027 a instituição informa e faculta a adoção antecipada; sem adesão, o teto ainda não obriga (art. 2º)." };
  return { estado: "ainda_nao_vigente", vale: false,
    texto: "Antes de 01/01/2027 a regra não vigora; o cálculo é simulação do que passa a valer com a adesão antecipada ou em 01/03/2027." };
}

function calcular(entrada) {
  const extras = new Set(entrada.feriadosExtras || []);
  const teto = entrada.limitePersonalizado != null
    ? entrada.limitePersonalizado : TETOS[entrada.tipoConta];
  const vig = vigencia(entrada.referencia, entrada.adesaoAntecipada);
  const tetoVale = vig.vale && teto != null;
  const grupos = new Map();
  const grupoDe = (momento) => {
    const janela = janelaDoMomento(momento, extras);
    if (!janela) return null;
    if (!grupos.has(janela.inicio)) {
      grupos.set(janela.inicio, { janela, creditos: 0, pagamentos: 0, quantidade: 0 });
    }
    return grupos.get(janela.inicio);
  };
  let totalCreditos = 0;
  for (const credito of entrada.creditos) {
    totalCreditos += credito.valor;
    const grupo = grupoDe(credito.momento);
    if (grupo) { grupo.creditos += credito.valor; grupo.quantidade += 1; }
  }
  let totalPagamentos = 0;
  for (const pagamento of entrada.pagamentos) {
    totalPagamentos += pagamento.valor;
    const grupo = grupoDe(pagamento.momento);
    if (grupo) grupo.pagamentos += pagamento.valor;
  }
  let retido = 0;
  let proximaLiberacao = null;
  const janelas = [...grupos.values()]
    .sort((a, b) => a.janela.inicio - b.janela.inicio)
    .map((grupo) => {
      const liberada = entrada.referencia >= grupo.janela.liberacao;
      let retidoJanela = 0;
      let tetoRestante = null;
      if (tetoVale && !liberada) {
        tetoRestante = Math.max(teto - grupo.pagamentos, 0);
        retidoJanela = Math.max(grupo.creditos - teto, 0);
      }
      retido += retidoJanela;
      if (retidoJanela > 0 && (proximaLiberacao == null || grupo.janela.liberacao < proximaLiberacao)) {
        proximaLiberacao = grupo.janela.liberacao;
      }
      return { inicio: grupo.janela.inicio, fim: grupo.janela.fim, tipos: grupo.janela.tipos,
               liberacao: grupo.janela.liberacao, jaLiberada: liberada,
               creditos: grupo.creditos, pagamentos: grupo.pagamentos,
               quantidade: grupo.quantidade, tetoRestante, retido: retidoJanela };
    });
  const disponivel = entrada.saldoAnterior + totalCreditos - totalPagamentos - retido;
  return { teto, vigencia: vig, disponivel, retido, proximaLiberacao, janelas,
           totalCreditos, totalPagamentos };
}

function paraCentavos(texto, campo) {
  const limpo = String(texto).trim().replace(/\./g, "").replace(",", ".");
  if (!/^\d+(\.\d{1,2})?$/.test(limpo)) throw new Error(campo + ": informe um valor em reais, por exemplo 10000 ou 10000,50.");
  const centavos = Math.round(Number(limpo) * 100);
  if (centavos > 99999999999) throw new Error(campo + ": valor acima do máximo suportado.");
  return centavos;
}
function formatarReais(centavos) {
  const sinal = centavos < 0 ? "-" : "";
  const absoluto = Math.abs(centavos);
  const inteiro = String(Math.floor(absoluto / 100)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return sinal + "R$ " + inteiro + "," + String(absoluto % 100).padStart(2, "0");
}
function analisarMomento(texto, campo) {
  const casamento = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(String(texto).trim());
  if (!casamento) throw new Error(campo + ": informe data e hora.");
  const [, ano, mes, dia, hora, minuto] = casamento.map(Number);
  return Date.UTC(ano, mes - 1, dia, hora, minuto);
}
function formatarMomento(ms) {
  const d = new Date(ms);
  const dias = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"];
  const p = (n) => String(n).padStart(2, "0");
  return dias[d.getUTCDay()] + ", " + p(d.getUTCDate()) + "/" + p(d.getUTCMonth() + 1) +
    "/" + d.getUTCFullYear() + " às " + p(d.getUTCHours()) + "h" + p(d.getUTCMinutes());
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { calcular, janelaDoMomento, feriadosDoAno, paraCentavos, formatarReais };
}

/* Interface: só no navegador. Texto sempre por textContent. */
if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id);
  const NOMES_TIPO = { noturno: "noite", fim_de_semana: "fim de semana", feriado: "feriado" };
  let contadorCredito = 0;

  function linhaCredito(valor, momento) {
    contadorCredito += 1;
    const id = contadorCredito;
    const caixa = document.createElement("div");
    caixa.className = "credito";
    const rotuloValor = document.createElement("label");
    rotuloValor.htmlFor = "credito-valor-" + id;
    rotuloValor.textContent = "Valor (R$)";
    const campoValor = document.createElement("input");
    campoValor.id = "credito-valor-" + id;
    campoValor.className = "credito-valor";
    campoValor.inputMode = "decimal";
    campoValor.value = valor;
    const rotuloMomento = document.createElement("label");
    rotuloMomento.htmlFor = "credito-momento-" + id;
    rotuloMomento.textContent = "Recebido em";
    const campoMomento = document.createElement("input");
    campoMomento.id = "credito-momento-" + id;
    campoMomento.className = "credito-momento";
    campoMomento.type = "datetime-local";
    campoMomento.value = momento;
    const remover = document.createElement("button");
    remover.type = "button";
    remover.className = "remover";
    remover.textContent = "Remover";
    remover.setAttribute("aria-label", "Remover este crédito");
    remover.addEventListener("click", () => { caixa.remove(); atualizar(); });
    const blocoValor = document.createElement("div");
    blocoValor.append(rotuloValor, campoValor);
    const blocoMomento = document.createElement("div");
    blocoMomento.append(rotuloMomento, campoMomento);
    caixa.append(blocoValor, blocoMomento, remover);
    $("creditos").append(caixa);
  }

  function lerEntrada() {
    const referencia = analisarMomento($("referencia").value, "Conferir em");
    const creditos = [...document.querySelectorAll(".credito")].map((linha) => ({
      valor: paraCentavos(linha.querySelector(".credito-valor").value, "Crédito"),
      momento: analisarMomento(linha.querySelector(".credito-momento").value, "Recebido em"),
    }));
    const pagamentosValor = paraCentavos($("pagamentos").value || "0", "Pagamentos");
    return {
      tipoConta: $("tipo-conta").value,
      saldoAnterior: paraCentavos($("saldo-anterior").value || "0", "Saldo anterior"),
      creditos,
      pagamentos: pagamentosValor > 0 ? [{ valor: pagamentosValor, momento: referencia }] : [],
      referencia,
      adesaoAntecipada: $("adesao").checked,
    };
  }

  function atualizar() {
    const erro = $("erro");
    const carregando = $("carregando");
    if (carregando) carregando.hidden = true;
    document.querySelector(".resultado").setAttribute("aria-busy", "false");
    try {
      const entrada = lerEntrada();
      const resultado = calcular(entrada);
      erro.hidden = true;
      $("vigencia").textContent = resultado.vigencia.texto;
      $("disponivel").textContent = formatarReais(resultado.disponivel);
      $("retido").textContent = formatarReais(resultado.retido);
      $("liberacao").textContent = resultado.proximaLiberacao
        ? formatarMomento(resultado.proximaLiberacao) : "sem retenção";
      const base = Math.max(resultado.disponivel + resultado.retido, 1);
      $("regua-disponivel").style.width = Math.max(0, (resultado.disponivel / base) * 100) + "%";
      $("regua-retido").style.width = (resultado.retido / base) * 100 + "%";
      if (resultado.proximaLiberacao) {
        const horas = Math.max(0, Math.round((resultado.proximaLiberacao - entrada.referencia) / 3600000));
        $("contagem").textContent = "Faltam cerca de " + horas + "h para o excedente liberar, contando da data de conferência.";
      } else {
        $("contagem").textContent = "Nada retido nesta conferência: o que entrou está usável.";
      }
      const caixaJanelas = $("janelas");
      caixaJanelas.replaceChildren();
      if (resultado.janelas.length === 0) {
        const vazio = document.createElement("p");
        vazio.className = "vazio";
        vazio.textContent = "Nenhum crédito caiu em janela de referência: noite, fim de semana e feriado não retêm nada aqui.";
        caixaJanelas.append(vazio);
      }
      for (const janela of resultado.janelas) {
        const cartao = document.createElement("article");
        cartao.className = "janela";
        const titulo = document.createElement("h3");
        for (const tipo of janela.tipos) {
          const selo = document.createElement("span");
          selo.className = "selo-janela";
          selo.textContent = NOMES_TIPO[tipo];
          titulo.append(selo);
        }
        titulo.append(document.createTextNode(
          formatarMomento(janela.inicio) + " até " + formatarMomento(janela.fim)));
        const detalhe = document.createElement("p");
        detalhe.textContent = "Entraram " + formatarReais(janela.creditos) + " em " +
          janela.quantidade + (janela.quantidade === 1 ? " crédito" : " créditos") +
          ". Retido: " + formatarReais(janela.retido) +
          (janela.jaLiberada ? " (janela já liberada na conferência)"
            : ". Libera " + formatarMomento(janela.liberacao) + ".");
        cartao.append(titulo, detalhe);
        caixaJanelas.append(cartao);
      }
      const avisos = [
        "Saldo anterior à janela não consome o teto; cheque especial não é saldo anterior.",
        "Pagamento agendado para executar na janela também consome o teto acumulado.",
        "Fracionar pagamento para contornar o teto é vedado pela norma.",
      ];
      if (entrada.tipoConta === "pj_autorizada") {
        avisos.push("Instituição autorizada pelo Banco Central está fora dos tetos desta regra.");
      }
      const lista = $("avisos");
      lista.replaceChildren(...avisos.map((texto) => {
        const item = document.createElement("li");
        item.textContent = texto;
        return item;
      }));
    } catch (falha) {
      erro.textContent = falha.message;
      erro.hidden = false;
    }
  }

  const EXEMPLOS = {
    sexta: { tipo: "pessoa_natural", saldo: "1000", pagamentos: "0",
             creditos: [["10000", "2027-03-05T21:00"]], referencia: "2027-03-06T10:00" },
    loja: { tipo: "pj_nao_autorizada", saldo: "5000", pagamentos: "20000",
            creditos: [["30000", "2027-03-06T15:00"], ["15000", "2027-03-07T11:00"]],
            referencia: "2027-03-07T18:00" },
    feriado: { tipo: "pessoa_natural", saldo: "0", pagamentos: "0",
               creditos: [["9000", "2027-04-21T09:00"]], referencia: "2027-04-21T12:00" },
  };
  function aplicarExemplo(nome) {
    const exemplo = EXEMPLOS[nome];
    $("tipo-conta").value = exemplo.tipo;
    $("saldo-anterior").value = exemplo.saldo;
    $("pagamentos").value = exemplo.pagamentos;
    $("referencia").value = exemplo.referencia;
    $("creditos").replaceChildren();
    for (const [valor, momento] of exemplo.creditos) linhaCredito(valor, momento);
    atualizar();
  }

  document.querySelectorAll("[data-exemplo]").forEach((botao) => {
    botao.addEventListener("click", () => aplicarExemplo(botao.dataset.exemplo));
  });
  $("adicionar-credito").addEventListener("click", () => {
    linhaCredito("1000", $("referencia").value || "2027-03-06T10:00");
    atualizar();
  });
  $("formulario").addEventListener("input", atualizar);
  $("formulario").addEventListener("submit", (evento) => evento.preventDefault());
  aplicarExemplo("sexta");
}
