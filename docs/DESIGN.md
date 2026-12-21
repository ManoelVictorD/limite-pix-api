# Design da demo: talão de caixa e régua da janela

Identidade própria, nascida do objeto do produto: conferir dinheiro que
entrou fora do expediente é trabalho de caixa, então a interface é um
talão de conferência sobre verde-petróleo escuro, com papel quente, latão
e verde de liberação. Nada de paleta Armadaine, nada de cartão genérico
de painel recolordido: a estrutura é formulário-talão à esquerda e régua
do tempo à direita, com a barra disponível e retido animando a cada
digitação e a contagem de horas até a liberação.

## Tokens

Versionados em `demo/styles.css`: fundo `#0e201b`, papel `#f6f0df`,
tinta `#18251f`, verde `#146c4c`, menta `#7fd1ae`, latão `#b07d24`,
vermelho contido `#a83226`, raio 14px, título serifado do sistema
(Georgia), texto do sistema e número monoespaçado. Fonte do sistema é
escolha declarada: zero download, zero troca de fonte piscando, leitura
imediata no celular fraco; a personalidade vem do talão pautado, da régua
hachurada e da hierarquia, não de fonte baixada.

## Referências consideradas e decisão

Consulta obrigatória de 20/12/2026 feita antes de codar, com decisão por
item (adotado, adaptado ou rejeitado):

- Henry Desroches e Bruno Arizio: adotado o princípio de objeto
  assinatura único por projeto; aqui o objeto é a régua da janela.
- Ines Cherif e Luis Bizarro: adaptada a hierarquia editorial com um
  número dominante por tela; aqui disponível, retido e liberação mandam.
- David Heckhoff, ITom, Naresh Khatri e Jay Perry: consultados como
  repertório de interface de produto; rejeitado qualquer molde de
  dashboard com cartões iguais, porque o tipo é calculadora de conferência.
- GSAP ScrollTrigger e Lenis: rejeitados nesta demo; a página é curta,
  o movimento que importa é a barra reagindo ao cálculo, e rolagem suave
  por biblioteca pesaria sem servir ao talão.
- Three.js e OGL: rejeitados; cena 3D não explica teto nem liberação e
  quebraria o orçamento de celular.
- Skills oil-ui, superdesign-skill, ui-craft e designtaste: tratadas como
  referência de acabamento; a regra interna do programa manda sobre elas.
- Anti-referências: painel administrativo genérico, gradiente roxo de
  molde de IA, cartão branco flutuando sem objeto, ícone decorativo sem
  função.

Licenças: nenhuma biblioteca visual de terceiros embarcada; axe-core
(MPL-2.0) é ferramenta de teste, não vai para a demo publicada.

## Stack e orçamento

HTML, CSS e JavaScript puros justificados: a demo é uma calculadora de
uma tela com núcleo espelhado testado contra a API; Astro ou Vite
adicionariam build sem ganho de interação aqui. O teto não é o HTML
puro: é o orçamento medido em `scripts/perf_budget.py` (demo inteira
abaixo de 60 KB gzip, sem fonte baixada, sem imagem pesada), degradação
sem JavaScript com a regra legível no texto, movimento reduzido
respeitado e alvo de toque de 44px. Se a demo crescer para várias telas,
a decisão deve ser revisitada neste arquivo.

## Responsividade e estados

Matriz de 320, 390, 430, 768, 1024, 1280, 1440 e 1920 px verificada por
`scripts/qa_visual.py`: zero rolagem horizontal, console silencioso,
axe sem violações critical ou serious e capturas desktop, tablet e
mobile com baselines versionadas. Estados completos: carregando com
aria-busy e aviso próprio que some no primeiro cálculo sem deslocar o
talão, vazio sem crédito em janela com a próxima ação legível, erro
inline sem perder o digitado e com recuperação pelo exemplo pronto,
sucesso com números e contagem, hover, focus visível, active e campo
desabilitado não se aplica porque nada trava a digitação. Os três
estados são exercidos no navegador por `scripts/console_check.py` e
pelo QA visual, não só desenhados. Valor extremo quebra linha no
número em vez de estourar o cartão.
