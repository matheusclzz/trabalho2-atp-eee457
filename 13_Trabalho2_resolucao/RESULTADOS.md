# RESULTADOS — Trabalho 2 (diário)

## 12/12/2026 — Passo 1: GitHub e decisões

- GitHub `acslima/EEE457` clonado em `C:\ATP\work\T2\gh\EEE457`. `git log --since=2026-12-02`: **nenhum commit novo** (o último é `8b1ca11`, de 02/12, "organizando novamente"). Nada mudou em relação à cópia local da pasta 08.
- Fontes lidas: enunciado (pasta 09), `data/Desafio2` (Tables 4-15 a 4-23), `sil_ckt.py`, `cinco_criterios.md`, `lt138kv_polygon7.py`, notebook `12_.../01_exercicio_lina_longa.ipynb`, PDF do exemplo da pasta 10 e `stb-65.pdf` (parâmetros da 102–1503).
- `scripts/sil_cenarios.py` gerou `sil_cenarios.csv`. **SIL da 102–1503 atual = 920,5 MW** (Zc = 271,6 Ω).
- `DECISOES.md` escrito (D0–D7). **Parado para revisão do chat.**
- Nota: o `HANDOFF.md` é do T1. Ele cita `12_Trabalho2_resolucao`, mas a pasta 12 já guarda as aulas de compensação; a pasta do T2 é a **13**, como manda o `CLAUDE_T2.md`.

## 12/12/2026 — Passo 2: equivalentes sem a LT 102–1503

- Script `scripts/equivalentes_sem_linha.py` gerou `equivalentes.csv`. Ele parte de `stb65_Yn_60Hz_semcargas.mat` e retira o quadripolo da LT:
  - **série:** exata, pelo bloco Yn[102,1503]. Termos fora da diagonal em sequências: 4,6e-6 S (abaixo de 1e-5). Z série seq. 1 = **3,122 + j49,016 Ω**, que confere. Seq. 0 = 26,81 + j211,87 Ω;
  - **shunt:** π exato. Em cada sequência resolvi z/km a partir de Zc·sinh(γℓ) = −1/Y12, com b da geometria real da LT (LINE CONSTANTS do ATP sobre os cartões LCC "102 -> 1503" do STB-65, ρ = 1000 Ω·m): b1 = 4,7211 µS/km, b0 = 3,1478 µS/km.
  - **Constatação:** o z/km obtido da matriz é 0,0225 + j0,3520 (seq. 1) e 0,1977 + j1,5372 (seq. 0). A seq. 1 bate com a geometria física (LINE CONSTANTS: 0,0229 + j0,3519). A seq. 0 bate com a tabela "per km" do `stb-65.pdf` (0,1964 + j1,5357), e não com a geometria (0,365 + j1,419). Ou seja, a Yn do professor usa z0 da tabela. Como a parte série sai da própria Yn, o método herda o que o professor usou.
- **Validação do método** com S. Simão–Jaguara, retirando a L020 e comparando com a Tabela 1 do PDF da pasta 10:

| Barra | R1 | X1 | R0 | X0 | (professor) |
|---|---|---|---|---|---|
| S. Simão 370 | 0,811 | 30,960 | 1,407 | 26,385 | 0,844 / 30,964 / 1,398 / 26,365 |
| Jaguara 325 | 1,884 | 60,515 | 4,833 | 60,198 | 1,913 / 60,756 / 5,000 / 60,022 |

  X1 e X0 ficam a até 0,4 % dos valores do professor; R, a até 3,5 % (ele injetou corrente no ATP com o modelo completo). **Método validado.**
- Conferência: o caso "com a linha" reproduz exatamente o CSV do GitHub (102: 6,394 + j98,258; 1503: 7,114 + j107,583).

**Equivalentes, em Ω:**

| Caso | Barra | Z1 | Z0 | Scc3φ (MVA) |
|---|---|---|---|---|
| **Principal (sem a linha)** | Poços 102 | 7,388 + j119,764 | 67,915 + j447,126 | 2083 |
| **Principal (sem a linha)** | Itajubá 1503 | 10,919 + j166,705 | 116,386 + j629,633 | 1496 |
| Sensibilidade (CSV) | Poços 102 | 6,394 + j98,258 | 69,580 + j357,182 | 2539 |
| Sensibilidade (CSV) | Itajubá 1503 | 7,114 + j107,583 | 80,041 + j395,532 | 2319 |

  A estimativa do chat (Z1 ≈ 7,4 + j119,7 e 10,9 + j166,6) confere. Em Z0 de Itajubá a diferença é de 2 % (estimativa 121,8 + j643,2). Itajubá é a barra mais fraca, então a energização por Itajubá deve ser a mais severa, como Jaguara no exemplo. **Parado para revisão do chat.**

## 12/12/2026 — Passo 5 adiantado: modelo ATP e energização da linha atual (referência)

- `scripts/montar_t2.py` monta o .atp no formato do exemplo da pasta 10: dois casos independentes no mesmo arquivo, com AC3PH 408 248,29 V e Tstart = −1 s, LINERL3S (51–53, R/L em Ω e mH) com os equivalentes de `equivalentes.csv`, SWIT_3XT e a LT.
  - **Caso A:** fecha em Poços (`APOCS`→`APLTX`); terminal aberto `AIABR`.
  - **Caso B:** fecha em Itajubá (`BITAJ`→`BILTX`); terminal aberto `BPABR`.
  - A linha atual são os 4 blocos JMarti "102 -> 1503" do STB-65 (`stb65_3.atp`; F2, 3×Rail, 23,33 + 46,67 + 46,67 + 23,33 km, transposição embutida), só com os nós renomeados.
  - Δt = 2 µs.
- **Regime (Ferranti, disjuntor fechado desde t = −1 s)**, arquivo `cenarios/atual/regime.lis`. Terminal aberto: ATP 1,1066 pu (A) e 1,1463 pu (B). Python, quadripolo exato com z1 e y1 do LINE CONSTANTS e equivalente em série: 1,1049 e 1,1439. Barra da fonte: ATP 1,088 e 1,127; Python 1,087 e 1,125. **Diferença ≤ 0,2 %.**
- `scripts/rodar_t2.py atual [--eq com_linha_CSV]`: 34 fechamentos de 16,667 a 33,167 ms (passo 0,5 ms, 3 polos simultâneos), item (e) sem falta e item (f) com fase A em curto franco no terminal aberto desde t = −1 s; Tmax = 200 ms. Testei Tmax = 75 ms e os picos saem idênticos. São 68 simulações em cerca de 8 s. Saídas: `cenarios/atual[_csv]/varredura.csv`, `resumo.csv`, `pior_e/f.atp/.lis/.png`.

**Linha atual 3×Rail, picos máximos (pu) no pior instante:**

| Item | Lado que energiza | Nó | Principal (sem a linha) | Sensib. (CSV) |
|---|---|---|---|---|
| (e) | Poços | aberto (Itajubá) | **2,097** | 2,143 |
| (e) | Poços | fonte | 1,898 | 1,910 |
| (e) | Itajubá | aberto (Poços) | 2,031 | 2,105 |
| (e) | Itajubá | fonte | 1,923 | 1,934 |
| (f) fases sãs | Poços | aberto | 2,801 | 2,694 |
| (f) fases sãs | Poços | fonte | 2,482 | 2,314 |
| (f) fases sãs | Itajubá | aberto | **3,067** | 2,701 |
| (f) fases sãs | Itajubá | fonte | 2,775 | 2,359 |

- Em (e), o pior lado é Poços: 2,10 contra 2,03 pu. Isso contraria a expectativa de que o lado fraco seria o pior; com 140 km a diferença entre os lados é pequena.
- Em (f), o pior lado é Itajubá (3,07 pu). Com falta, a rede mais fraca pesa: depois do fechamento, as fases sãs ficam oscilando em baixa frequência acima de 2 pu (figura `pior_f.png`). Com os equivalentes do CSV (rede mais forte), (f) cai para 2,70 pu. **A escolha dos equivalentes (D4) muda (f) em cerca de 0,37 pu.**

## 12/12/2026 — Passos 4 a 6: LCCs LPNE, regime e lote (e)/(f)

- `scripts/lpne_lcc.py` gerou as 19 LTs LPNE (CSH6 ×8, CSH2 ×3, CST4 ×3, CSH7 ×5), com JMarti em 4 trechos e a transposição do STB-65. Geometrias das Figs. 4-19/20/21/23 da EPE. Diâmetro e alma de aço vêm do `condutores-caa.csv`; R por subcondutor foi calibrado para reproduzir o r1 do Desafio2.
  - `validacao_lcc.csv`: r1, x1 e b1 ficam a até 0,13 % do Desafio2 e b0 a até 1,1 %.
  - **A sequência zero fica fora do limite de 3 %:** r0 de +10 a +13 % e x0 de −5 a −6 %. É o mesmo desvio do T1, e a causa são os para-raios, que a EPE não informa. Sensibilidade na CSH6 Rail:

| Para-raios | Desvio de r0 | Desvio de x0 |
|---|---|---|
| OPGW + EHS (convenção do T1, mantida) | +12 % | −5 % |
| 2 OPGW | +5 % | −19 % |
| 2 EHS | +13 % | +16 % |

  Mantive a convenção do T1, que é a mesma em todos os cenários, sem calibrar. **O chat precisa decidir se aceita.**
- `scripts/lcc_jmarti.py` (cópia do T2): o campo de comprimento do cartão de frequência passou para 8 caracteres (colunas 45–52, como no STB-65), para aceitar 23,3333 km.
- `scripts/regime_t2.py` → `regime.csv`. Ferranti do ATP contra o quadripolo exato em Python nos 20 cenários: **desvio máximo de 0,31 %**. Não foi preciso Bergeron; o problema do JMarti do T1 era só no corredor de 6 fases. Terminal aberto (energiza por Poços / por Itajubá): atual 1,107/1,146; CSH2 e CST4 ≈ 1,14/1,19; CSH6 ≈ 1,166/1,238; CSH7 ≈ 1,195/1,282.
- Lote: `rodar_t2.py` para os 19 cenários LPNE, com os dois conjuntos de equivalentes, 68 simulações cada. `scripts/consolidar_transitorios.py` gera `transitorios.csv`.

**Equivalentes sem a linha (principal), pior lado:**

| Config. | (e) pu | (f) pu (fases sãs) |
|---|---|---|
| Atual 3×Rail | 2,097 (Poços) | 3,067 (Itajubá) |
| CST4 (3 cabos) | 2,229–2,232 | 3,240–3,247 |
| CSH2 (3) | 2,269–2,312 | 3,265–3,303 |
| CSH6 (8) | 2,410–2,420 | 3,344–3,369 |
| CSH7 (5) | 2,521–2,523 | 3,516–3,520 |

  Com os equivalentes do CSV, os valores caem cerca de 0,2 pu em (e) e 0,4 pu em (f), e a ordem entre configurações se mantém.

**Leitura dos resultados:**
- Quanto maior a SIL (menor Zc, mais capacitância), maior a sobretensão. Ferranti e sobretensões crescem na ordem atual → CST4/CSH2 → CSH6 → CSH7. Nos LPNE o pior lado passa a ser Itajubá, o mais fraco, também em (e).
- **Isso confirma o risco da D1:** dentro da CSH6, (e) varia só 0,010 pu (2,410–2,420) e (f) 0,025 pu entre os 8 cabos, abaixo da resolução de 0,02 pu definida. No radar só da CSH6, os vértices (e) e (f) refletem diferenças de 1 %, que a normalização min-max amplia para 0–100 %. Entre configurações a diferença chega a 0,3 pu e é física. Recomendo que o chat reavalie se o radar principal deve ser o amplo.

## 12/12/2026 — Revisão do chat aplicada: sensibilidade de z0, critérios (a)–(d) e radares

- `DECISOES.md` atualizado com as decisões finais (VALIDACAO_T2.md, rodada 1). O radar principal passou a ser o amplo.
- **Sensibilidade de z0** (`scripts/sens_z0.py` → `sens_z0.csv`): para-raios 2 OPGW e 2 EHS. Rodei as 4 configurações com Rail, e não só os extremos, para conferir a ordem completa. Equivalentes principais, (f) em pu:

| Config. | OPGW + EHS (T1) | 2 OPGW | 2 EHS |
|---|---|---|---|
| CST4 Rail | 3,240 | 3,221 | 3,252 |
| CSH2 Rail | 3,265 | 3,261 | 3,267 |
| CSH6 Rail | 3,344 | 3,340 | 3,356 |
| CSH7 Rail | 3,517 | 3,509 | 3,525 |

  **A ordem CST4 < CSH2 < CSH6 < CSH7 se mantém nas três hipóteses**, com variação de no máximo ±0,02 pu. Em (e) a variação também fica em ±0,015 pu.
- **Critérios (a)–(d)** (`scripts/criterios_regime.py` → `criterios_regime.csv`): P = 921 MW, fp = 0,92, I = 1156 A. A linha atual (tabela do stb-65.pdf) entra só como referência: ΔV = 8,51 %, perdas = 11,02 MW (1,20 %), P_max = 5236 MW.

| Faixa nos candidatos | ΔV% (b) | Perdas MW (c) | P_max MW (d) |
|---|---|---|---|
| CST4/CSH2 | 6,60–6,81 | 8,47–9,88 | 6643–6741 |
| CSH6 | 5,33–5,71 | 5,72–9,32 | 8080–8169 |
| CSH7 | 4,69–4,93 | 5,72–7,86 | 9315–9418 |

  Os complementares também estão no CSV: regulação e perdas pelo quadripolo exato, P_max com os equivalentes em série, fp = 1 e 1/|A|. Com os equivalentes em série, P_max cai para 771–799 MW, porque as fontes dominam. O Ferranti da linha sozinha (1/|A|) é 1,016–1,017 em todos os cenários; 140 km é curto para diferenciar.
- **Radares** (`scripts/radar_t2.py` → `areas.csv`, `radar_principal.png`, `radar_sensibilidade_csv.png`, `radar_csh6.png`): 6 vértices (a)–(f), min-max sobre os 19 candidatos, (b), (c), (e) e (f) invertidos, linha atual tracejada fora da normalização. Como robustez, calculei também a área média sobre as 60 ordenações distintas dos vértices: a área depende de quais critérios ficam vizinhos no polígono.

| Cenário | Principal | CSV | fp = 1 | Média das ordens | Média das ordens (CSV) |
|---|---|---|---|---|---|
| **CSH6 Bluejay** | **50,3 % (1º)** | 49,1 % (2º) | **60,3 % (1º)** | **49,2 % (1º)** | **50,0 % (1º)** |
| CSH7 Bluejay | 50,0 % (2º) | **50,0 % (1º)** | 50,0 % (2º) | 40,0 % | 40,0 % |
| CSH6 Ortolan | 47,5 % | 46,4 % | 54,8 % | 46,5 % (2º) | 47,4 % (2º) |
| CST4 Bluejay (melhor 4 cabos) | 23,7 % | 24,0 % | 26,4 % | | |

**Leitura:**
- **Vencedor: 500CSH6 com 6×Bluejay.** Na ordem do enunciado ele ganha da CSH7 Bluejay por só 0,3 ponto, e com os equivalentes do CSV perde por 0,95 ponto. A CSH7 Bluejay soma tudo nos 4 vértices de regime, que são vizinhos no polígono, e zero em (e) e (f). Na média das ordenações, a CSH6 Bluejay fica 9 pontos à frente com os dois equivalentes. Ela é o compromisso: perde pouco em regime e fica no meio da escala de sobretensão.
- Bluejay, o maior cabo, vence dentro de cada torre, como Bittern no exemplo de 138 kV. Dentro de cada geometria, (e) e (f) praticamente não mudam, e os critérios de regime favorecem cabos maiores.
- O conflito é o esperado. Os LPNE de 4 cabos (CST4 e CSH2) ganham em (e) e (f) e perdem nos outros quatro vértices. A CSH7 é o oposto. A linha atual ficaria com nota máxima em sobretensão e zero nos outros quatro.
- Valores de (e) e (f) sem resistor de pré-inserção e sem para-raios de ZnO: servem para comparar as alternativas, não para dimensionar o projeto.

## 12/12/2026 — Rodada 2 do chat e rascunho do relatório

- **P_max "com equivalentes" retirada** de `criterios_regime.py`/`.csv`, a pedido do chat. Somar as duas impedâncias de curto-circuito ignora os caminhos pela rede, e o número não é limite de transmissão. O vértice (d) continua V²/(x₁ℓ).
- `radar_t2.py`: o rótulo "(a) Ampacidade" foi afastado do eixo (pad = 14). A área média sobre as 60 ordenações agora é conferida a cada execução contra a forma fechada [(Σs)² − Σs²]/30.
- Resultado declarado: **500CSH6 6×Bluejay** (VALIDACAO_T2, rodada 2).
- Figuras do relatório (`scripts/figuras_relatorio.py` → `figuras/`): `fig_transitorios.png` (e, f por cenário, com os dois equivalentes), `fig_varredura_vencedor.png` e `fig_onda_vencedor.png`.
- **Rascunho do relatório:** `Trabalho2_Desempenho_LT500_Pocos_Itajuba.docx`, com 10 páginas, 11 tabelas e 6 figuras, no formato do T1 (A4, margens de 2 cm, Arial 11). Gerado por `scripts/relatorio_t2.js` (docx-js), que lê todos os números dos CSVs; nenhum número foi digitado à mão. Conferido renderizando no Word e convertendo para PDF.
  - Conferência das afirmações do texto contra os CSVs. A regulação pelo quadripolo e o ΔV% da fórmula invertem só um par de cenários, com diferença de 0,01 ponto; as perdas também invertem só um par, com 0,06 MW. Na linha atual, os equivalentes do CSV aumentam (e) em 0,05 pu, enquanto nas alternativas (e) diminui; o texto diz isso.
  - Ainda falta: nomes do grupo na capa.

## 12/12/2026 — Rodada 3 do chat: medição da oscilação, texto final, PDF e pasta de envio

- `scripts/medir_oscilacao.py` → `oscilacao_vencedor.csv` (CSH6 6×Bluejay, pior fechamento de (e) e (f), energização por Itajubá). O regime pós-manobra vem de um caso ATP com disjuntor (e falta) fechados desde t = −1 s; a oscilação é o sinal transitório menos esse regime.
  - **Frequência dominante (FFT): 137–139 Hz** (a estimativa do chat era ≈ 140 Hz).
  - **Constante de tempo** do ajuste de um modo: 58–219 ms, conforme a fase. O ajuste é grosseiro, porque há mais de um modo, mas confirma a ordem de 100 ms.
  - **Sobretensão temporária sustentada em (f)**, fases sãs, 60 Hz em regime: **1,63–1,74 pu no terminal aberto** e 1,53–1,60 pu na barra da fonte. O fim da simulação transitória dá o mesmo valor (1,63–1,74). A estimativa do chat era ≈ 1,6. Sem falta, o regime é só o Ferranti, 1,24 pu.
- Relatório (`relatorio_t2.js`), ajustes pedidos na rodada 3:
  - Seção 5.2: frequência medida, τ, fator de falta à terra (X₀/X₁ = 3,8) e "mais de 100 ms" no lugar do deslocamento de neutro.
  - Seção 5.1 e conclusão: o pior lado foi qualificado. Com os equivalentes do CSV, o pior lado em (e) é Poços na CST4 e na CSH2.
  - Nota da Tabela 10 sobre a ampacidade da linha atual (3 × 797,5 A) e sobre a P máx (limite teórico da linha isolada).
  - 4 000 A descrito como o teto da tabela da EPE.
  - Novo item nas conclusões com o custo da escolha em relação à linha atual.
  - Corrigidos o "par(es)" e a fórmula da área na Seção 7.
  - Separador de milhar não separável, para "4 000" não quebrar entre linhas.
- `ENVIO_Trabalho2/` (`scripts/montar_envio.py`; PDF exportado pelo Word): .docx, .pdf (10 páginas), LEIA-ME.txt e `Anexo_simulacoes_ATP/` com os CSVs e, para os 48 casos (20 cenários × 2 equivalentes + 8 da sensibilidade de para-raios), `pior_e.atp`, `pior_f.atp`, `varredura.csv` e `resumo.csv`.
  - Teste: `CSH6_Bluejay/pior_f.atp` do anexo, rodado sozinho em `C:\ATP\work\T2\teste_envio`, reproduz o pico de 3,344 pu.
- Pendente: nomes do grupo na capa (no .docx e no .pdf).

## 13/12/2026 — Validação do montador contra o ATPDraw do professor

- `scripts/validar_montador_ssj.py` → `validacao_montador_ssj.csv`. Montei com o `montar_t2.py` o exemplo da pasta 10: LT São Simão–Jaguara com os cartões JMarti do STB-65, equivalentes da Tabela 1 do PDF, fechamento em 16,6667 ms. Comparei com a Tabela 5 do PDF, que o professor obteve no ATPDraw.
- **Maior diferença: 0,026 pu nos 12 picos.** Terminal aberto: 2,583/1,904/2,161 pu contra 2,57/1,93/2,16 (energização por Jaguara) e 2,245/2,216/2,157 contra 2,26/2,20/2,16 (por S. Simão).
- A diferença residual vem dos cartões da linha: usei os da rede STB-65; o exemplo do professor elimina os para-raios (PhNo = 0).
- Conclusão: o `.atp` gerado por script equivale ao circuito montado no ATPDraw.

## 13/12/2026 — Critérios (b)/(c) no ATP, sensibilidade ao modelo de linha e caso no ATPDraw

- **(b) e (c) simulados no ATP com a linha carregada** (`scripts/carga_atp.py` → `carga_atp.csv`): fonte ideal de 1 pu em Poços, a LT e uma carga de impedância constante em Itajubá (921 MW, fp 0,92 a 1 pu). As potências vêm da solução fasorial de regime do `.lis`.
  - **Bergeron:** |Vr| a até 0,011 % e perdas a até 2,2 % do quadripolo em Python.
  - **JMarti:** |Vr| a até 0,27 %, mas as perdas saem erradas, de −5,1 a +5,0 MW, com valores negativos. O ajuste em frequência não resolve perdas de cerca de 0,5 % da potência transmitida. Conclusão: JMarti fica para os transitórios; os critérios de regime saem do quadripolo, conferido em Bergeron.
- **Sensibilidade dos transitórios ao modelo de linha** (`scripts/sens_bergeron.py` → `sens_bergeron.csv`): varredura completa em Bergeron para CST4, CSH6 e CSH7 Bluejay. Diferença em (e) de −0,032 a −0,003 pu e em (f) de −0,047 a +0,030 pu. A ordem entre configurações se mantém.
- **Validação do montador contra o ATPDraw do professor** (`validar_montador_ssj.py` → `validacao_montador_ssj.csv`): o exemplo S. Simão–Jaguara montado pelo script reproduz a Tabela 5 do professor com diferença máxima de 0,026 pu.
- **Caso vencedor montado na interface do ATPDraw 7.8** (`atpdraw/T2_CSH6_Bluejay.acp`). Partiu do `.acp` do exemplo do professor:
  - LINERL3S de Poços e Itajubá trocados;
  - 8 LCC trocados para 500CSH6 6×Bluejay (18 subcondutores e 2 para-raios, colados na aba Data e exportados/importados como `CSH6_Bluejay.alc`), com 23,33 e 46,67 km;
  - textos atualizados; rodado com F2.
  - Arquivos gerados pelo ATPDraw (`.atp`, `.pch`, `.lis`) copiados em `atpdraw/`. Figuras: `figuras/fig_atpdraw_circuito.png` (do metafile do ATPDraw), `fig_atpdraw_lcc_model.png` e `fig_atpdraw_lcc_data.png`.
  - `validar_atpdraw.py` → `validacao_atpdraw.csv`: ATPDraw × script com fechamento em 16,67 ms dá diferença máxima de 0,089 pu por fase. A causa é a orientação da transposição: no `.acp` do professor, o caso A energiza pela ponta d. Com a mesma orientação, a diferença cai para 0,047 pu.
  - Observação: o ATPDraw manteve os nomes de nó antigos da fonte e do disjuntor (SSFON, SSLT etc.) onde houve conflito de nomes. Eletricamente é o mesmo circuito.
- Relatório: nova Seção 3.4 (ATPDraw: 2 figuras e a validação), conferência de (b)/(c) no ATP na Seção 6 e sensibilidade Bergeron na Seção 5.3. Agora tem 12 páginas, 11 tabelas e 8 figuras. `ENVIO_Trabalho2` regenerado; o anexo inclui `atpdraw/` e os novos CSVs.

## 15–16/12/2026 — Auditoria completa (pedido do Matheus antes de fechar)

**Conferido por caminho independente, sem divergência:**
- GitHub do professor: nenhum commit novo (último `8b1ca11`).
- Tabelas do Desafio2 × PDF da EPE: 29 linhas (CSH1, CSH2, CSH6, CSH7, CST4), todas iguais.
- SIL, critérios (a)–(d), notas e áreas do radar recalculados só a partir dos CSVs de entrada: iguais.
- Constantes de linha com cálculo próprio (`auditoria_linha.py`): seq. + a até 0,07 % do ATP, seq. 0 a até 1,3 %.
- Regime de (f) por componentes simétricas, sem ATP: a até 0,004 pu do ATP.
- Os 96 `.atp` de pior caso do anexo, rodados de novo (`conferir_anexo.py`): a até 0,00005 pu do CSV. Rodam também no `tpbigm`.
- Exemplo S. Simão–Jaguara com os `.pch` do professor no nosso solver: 2,262/2,202/2,156 e 2,568/1,932/2,160, os valores do PDF.

**Erros encontrados e corrigidos:**
1. **O item (f) não existia no ATPDraw.** Só havia o (e). Agora há dois projetos, `T2_CSH6_Bluejay_item_e.acp` e `T2_CSH6_Bluejay_item_f.acp`, cada um com os dois lados, no pior instante de cada lado. O antigo `T2_CSH6_Bluejay.acp` saiu da pasta.
2. Nomes de nó do exemplo (SSFON, JALT...) trocados por POFON, POCOS, POLT, ITABR, ITFON, ITAJU, ITLT e POABR.
3. **Validação ATPDraw × script refeita.** A frase "0,047 pu com a mesma orientação" estava errada: no caso B a orientação não era a mesma. Com a LT orientada igual (trecho a em Poços), a diferença é de até 0,024 pu no pico que define cada critério e de até 0,080 pu nas demais fases. A causa é o ajuste JMarti próprio do ATPDraw (Internal calculation), e não "os para-raios eliminados", como eu havia escrito em 13/12.
4. **Para-raios:** eu afirmava que a EPE não os especifica. Ela especifica (seção 3.5 e Anexo 6.1), e são os que usamos. O desvio de z0 vem de considerar o cabo de aço contínuo; seccionado, r0 e x0 ficam a até 2,3 % da EPE.
5. **Diário de 12/12:** a Yn do professor não "usa z0 da tabela". Os cartões F2 têm para-raios segmentados (ISEG = 1). Os equivalentes não mudam, porque a série saiu da própria Yn.
6. `.atp` gerados com fim de linha `\r\r\n`: corrigido na origem e nos 97 arquivos já gravados.
7. r₁, x₁ e b₁ da linha atual apareciam no relatório com arredondamento falso (0,01960 em vez de 0,01964).
8. `sens_bergeron` (3 cenários) substituído por `robustez_bergeron.csv` (19 + atual).

**Robustez (`robustez.py`, ~9 700 simulações):**

| Variante | Muda (e) | Muda (f) | Maior área, ordem do enunciado | Maior área média (60 ordens) |
|---|---|---|---|---|
| Referência | | | CSH6 Bluejay 50,3 × 50,0 CSH7 Bluejay | CSH6 Bluejay 49,2 × 40,0 |
| fp = 1 | | | CSH6 60,3 × 50,0 | CSH6 56,3 × 40,0 |
| Equivalentes do CSV | −0,30 a −0,18 | −0,48 a −0,39 | CSH7 50,0 × 49,1 | CSH6 50,0 × 40,0 |
| Fechamento de 0,1 ms | até +0,002 | até +0,005 | CSH6 50,1 × 50,0 | CSH6 49,0 × 40,0 |
| Cabo de aço seccionado | −0,067 a +0,068 | −0,048 a +0,020 | CSH7 53,8 × 49,9 | CSH6 48,7 × 45,9 (Ortolan e Bluejay empatados) |
| Bergeron | −0,081 a −0,003 | −0,060 a +0,030 | CSH7 50,0 × 45,9 | CSH6 44,8 × 40,0 |

- Curto em outra fase, no meio ou no início da LT: (f) muda até 0,06 pu e a ordem das torres se mantém. Δt = 1 µs: sem mudança.
- **Conclusão:** a CSH6 6×Bluejay tem a maior área no caso de referência, que é o critério do enunciado, mas é um empate técnico com a CSH7 6×Bluejay. O relatório agora diz isso e justifica o desempate pela área média.
