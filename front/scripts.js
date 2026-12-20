const URL_API = "http://127.0.0.1:5000";

// Traduções exibidas no formulário. O valor enviado à API continua sendo o original do dataset.
const TRADUCOES = {
  wb_region: {
    "Africa": "África (registro antigo)",
    "East Asia and Pacific": "Leste Asiático e Pacífico",
    "Eastern and Southern Africa": "África Oriental e Austral",
    "Europe and Central Asia": "Europa e Ásia Central",
    "Latin America and Caribbean": "América Latina e Caribe",
    "Middle East, North Africa, Afghanistan, and Pakistan": "Oriente Médio, Norte da África, Afeganistão e Paquistão",
    "Other": "Outra",
    "South Asia": "Sul da Ásia",
    "Western and Central Africa": "África Ocidental e Central",
  },
  global_practice: {
    "Digital & AI": "Digital e IA",
    "Education": "Educação",
    "Energy": "Energia",
    "Environment, Natural Resources & the Blue Economy": "Meio ambiente e recursos naturais",
    "Farming and Agribusiness": "Agricultura e agronegócio",
    "Finance, Competitiveness and Innovation": "Finanças, competitividade e inovação",
    "Governance": "Governança",
    "Health, Nutrition & Population": "Saúde, nutrição e população",
    "Macroeconomics, Trade and Investment": "Macroeconomia, comércio e investimento",
    "Poverty and Equity": "Pobreza e equidade",
    "Social Policy": "Política social",
    "Social Sustainability and Inclusion": "Sustentabilidade social e inclusão",
    "Trade & Competitiveness": "Comércio e competitividade",
    "Transport and Logistics": "Transporte e logística",
    "Urban, Subnational Finance, Tourism, and Disaster Management": "Urbano, turismo e gestão de desastres",
    "Water": "Água e saneamento",
  },
  lending_instrument_type: {
    IPF: "Financiamento de projeto (IPF)",
    DPF: "Apoio a políticas (DPF)",
  },
  country_fcs_status: {
    "FCS": "Em situação de fragilidade/conflito",
    "non-FCS": "Sem fragilidade/conflito",
  },
};

const NOMES_METRICAS = {
  "Recall (insatisf.)": "Recall (projetos em risco)",
  "F1 (insatisf.)": "F1 (projetos em risco)",
  "Acurácia balanceada": "Acurácia balanceada",
};

const formulario = document.getElementById("formulario");
const botao = document.getElementById("botao-prever");
const caixaErro = document.getElementById("erro");
const caixaResultado = document.getElementById("resultado");
const textoResultado = document.getElementById("resultado-texto");
const detalheResultado = document.getElementById("resultado-detalhe");

const traduzir = (atributo, valor) => TRADUCOES[atributo]?.[valor] ?? valor;

function mostrarErro(mensagem) {
  caixaErro.textContent = mensagem;
  caixaErro.hidden = !mensagem;
}

function preencherSelects(categorias) {
  formulario.querySelectorAll("select[data-atributo]").forEach((select) => {
    const atributo = select.dataset.atributo;
    const opcoes = [...(categorias[atributo] ?? [])].sort((a, b) =>
      traduzir(atributo, a).localeCompare(traduzir(atributo, b), "pt-BR"),
    );
    select.replaceChildren(
      ...opcoes.map((valor) => new Option(traduzir(atributo, valor), valor)),
    );
  });
}

function mostrarMetricas(algoritmo, metricas) {
  const lista = document.getElementById("metricas");
  const linhas = [["Algoritmo", algoritmo]];
  Object.entries(NOMES_METRICAS).forEach(([chave, nome]) => {
    if (chave in metricas) linhas.push([nome, metricas[chave].toFixed(2)]);
  });
  lista.replaceChildren(
    ...linhas.flatMap(([termo, valor]) => {
      const dt = document.createElement("dt");
      const dd = document.createElement("dd");
      dt.textContent = termo;
      dd.textContent = valor;
      return [dt, dd];
    }),
  );
}

async function carregarOpcoes() {
  try {
    const resposta = await fetch(`${URL_API}/opcoes`);
    if (!resposta.ok) throw new Error();
    const dados = await resposta.json();
    preencherSelects(dados.categorias);
    mostrarMetricas(dados.algoritmo, dados.metricas_teste);
  } catch {
    mostrarErro("Não foi possível conectar à API. Verifique se o back-end está rodando em " + URL_API);
    botao.disabled = true;
  }
}

function lerFormulario() {
  const dados = Object.fromEntries(new FormData(formulario));
  dados.ano_aprovacao = Number(dados.ano_aprovacao);
  dados.duracao_anos = Number(dados.duracao_anos);
  return dados;
}

function validar(dados) {
  if (!Number.isInteger(dados.ano_aprovacao) || dados.ano_aprovacao < 1980 || dados.ano_aprovacao > 2035) {
    return "Informe um ano de aprovação entre 1980 e 2035.";
  }
  if (!Number.isInteger(dados.duracao_anos) || dados.duracao_anos < 0 || dados.duracao_anos > 25) {
    return "Informe uma duração entre 0 e 25 anos.";
  }
  return "";
}

function exibirResultado(resultado) {
  const emRisco = resultado.classe === 1;
  caixaResultado.className = `cartao resultado ${emRisco ? "insatisfatorio" : "satisfatorio"}`;
  textoResultado.textContent = emRisco
    ? "⚠ Risco de resultado insatisfatório"
    : "✓ Tendência de resultado satisfatório";
  detalheResultado.textContent = emRisco
    ? "Projetos com este perfil costumam entregar abaixo do planejado. Recomenda-se reforçar a supervisão."
    : "Projetos com este perfil costumam atingir os resultados planejados.";
}

async function prever(evento) {
  evento.preventDefault();
  mostrarErro("");
  const dados = lerFormulario();
  const mensagemValidacao = validar(dados);
  if (mensagemValidacao) {
    mostrarErro(mensagemValidacao);
    return;
  }

  botao.disabled = true;
  botao.textContent = "Avaliando…";
  try {
    const resposta = await fetch(`${URL_API}/predicao`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(dados),
    });
    const corpo = await resposta.json();
    if (!resposta.ok) throw new Error(corpo.mensagem ?? "Dados inválidos.");
    exibirResultado(corpo);
  } catch (erro) {
    mostrarErro(`Erro na predição: ${erro.message}`);
  } finally {
    botao.disabled = false;
    botao.textContent = "Avaliar projeto";
  }
}

formulario.addEventListener("submit", prever);
carregarOpcoes();
