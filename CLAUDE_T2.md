# Instruções para o Claude Code — Trabalho 2 (EEE457, UFRJ 2026/2)

Escrito pelo chat (revisor) em 12/12/2026. Leia este arquivo inteiro, depois `HANDOFF.md` (seções 3, 5 e 8 valem também aqui). O T1 está encerrado; não mexa em `11_Trabalho1_resolucao/` exceto para copiar scripts.

## 0. Enunciado (Classroom, 02/12; entrega sex 18/12, 23:59)

Texto em `09_TRABALHO_2_Enunciado/00_POSTAGEM.txt`. Resumo: calcular a potência natural (SIL) do circuito de 500 kV do grupo; usar esse valor para escolher circuitos de potência natural elevada; implementar no ATPDraw **só** o circuito, com tensão atrás de impedância (equivalentes de seq. + e 0) nos dois terminais; avaliar (a) ampacidade em regime, (b) perfil de tensão, (c) perdas, (d) potência máxima, (e) sobretensão de energização, (f) sobretensão de energização com uma fase em curto. Em (e) e (f), energizar pelos **dois** terminais. Resultado final = cenário de **maior área** do polígono (radar), como em `09_TRABALHO_2_Enunciado/Exemplo/fig_radar_bars.pdf`.

**Circuito do grupo: LT 500 kV Poços de Caldas (barra 102, POCOS----500) – Itajubá (barra 1503, ITAJUBA--500), 140 km, circuito simples, STB-65. SIL atual ≈ 921 MW** (tabela do `00_LEIA-ME_Indice_e_Plano.md`; recalcular).

## 1. Regra permanente: consultar o GitHub do professor

Repositório: https://github.com/acslima/EEE457 (cópia local: `08_Github_da_disciplina/repo_EEE457`, de 02/12).

- **No início de cada sessão**, clonar/atualizar em `C:\ATP\work\T2\gh\EEE457` (`git clone` ou `git pull`) e rodar `git log --since=2026-12-02 --stat`. Se houver commit novo, **parar**, listar o que mudou em `13_Trabalho2_resolucao/RESULTADOS.md` e avisar o Matheus antes de seguir. Em 12/12 o último commit é `8b1ca11` (02/12, "organizando novamente"); nada posterior.
- Arquivos do GitHub que o T2 usa (todos devem ser lidos antes de começar):
  - `data/Desafio2/*.csv` — **tabelas dedicadas ao T2**: por configuração EPE e por cabo, `Normal [A]`, `Emerg. [A]`, r1, x1, b1, r0, x0, b0 (e mútuos no circuito duplo), `Zc`, `Pn [MW]`, `Ir [A]`. As de 500 kV são Table_4-15 a 4-23. `data/Desafio2/sil_ckt.py` é a rotina do professor para Zc e Pn (Zc = √(x1/b1), Pn = V²/Zc).
  - `sistema_teste/STB65_equivalentes/` — `stb65_Zcc_60Hz_semcargas.csv` (equivalentes por barra, rede sem cargas), `stb65_Zcc_60Hz.csv` (com cargas), `stb65_Yn_60Hz_semcargas.mat` (matriz nodal trifásica 195×195; nós nomeados `B0102A` etc. no campo `no`), `zcc_60hz.py` (rotina do professor: Zn = inv(Yn), Fortescue no bloco 3×3).
  - `sistema_teste/STB65/stb65.acp` e `stb-65.pdf` — dados da linha 102–1503 atual (parâmetros por km, torre).
  - `data/EPE-DEE-NT-012-2018-rev1.pdf` — geometrias das torres 500CSH2, CST4, CDV4, CSH6, CSH7.
  - `scripts/lt138kv_polygon7.py` (+ `_listing`) — **referência do radar**: normalização, inversão dos critérios "menor é melhor", cálculo da área e figura radar + barras. Reproduzir o mesmo estilo de figura.
  - `intro_notebooks/cinco_criterios.md` — definições do professor para perdas, ampacidade, perfil V (regulação), P nominal (SIL) e P máxima (V²/(X·ℓ)).
  - `aplicativo-lt/` (`lt_core.py`, `line_cable_param.py`, `condutores-caa.csv`) — rotina de parâmetros e ampacidade, se precisar recalcular.
- Material do Classroom posterior ao enunciado: **pasta 10** (postagem de 09/12, "Para ilustrar a parte de energização de um circuito dedicado…"): `Energizacao_LT500_SSimao_Jaguara.pdf` + `.acp`. É o gabarito do modelo de (e) e (f). Já validado no T1 (`11_.../validacao_SSimao_Jaguara/`).

## 1b. Decisões em aberto — VOCÊ (Claude Code) decide, com evidência

O enunciado não fixa vários pontos e o Matheus não sabe respondê-los. Cabe a você decidir, **antes de rodar o lote**, cada item da lista abaixo. Para cada um: (1) procure evidência nas fontes indicadas; (2) escreva em `13_Trabalho2_resolucao/DECISOES.md` a decisão, a fonte (arquivo + página/célula) e a justificativa em 2–4 linhas; (3) se não houver evidência, adote a recomendação do chat e declare como premissa. O chat revisa o `DECISOES.md` antes do lote (ponto de parada).

Fontes a consultar, nesta ordem:
- `12_Aulas_Compensacao_Reativos_LT500_600km/` — material novo (aulas de 27/10 e notebook `01_exercicio_lina_longa.ipynb`). O notebook mostra o raciocínio do professor: Pn da configuração **original 500CSH1 (4×Rail)** e de **alternativas LPNE 500CSH2 e 500CSH6 (6×Rail)**, com Ferranti 1/|A|. As aulas usam Pc = V²/Re{Zc}, quadripolos exatos, Ferranti em vazio, perfil ao longo da linha.
- `10_Exemplo_Energizacao_SSimao_Jaguara/` (PDF + .acp) — método do professor para (e) e equivalentes.
- `09_TRABALHO_2_Enunciado/` e `repo_EEE457/scripts/lt138kv_polygon7.py` + `fig_radar_bars.*` + `intro_notebooks/cinco_criterios.md` — como o professor monta e normaliza o radar.
- `04_Exercicio_Compensacao_LT500_600km/` (cmpns01/02), `05_Sistema_Teste_STB65/stb-65.pdf`, `07_.../` (arquivos da Ana) e `11_Trabalho1_resolucao/` (o que já fizemos e as convenções adotadas).
- GitHub atualizado (seção 1).

| # | Pergunta | Recomendação do chat (default) |
|---|---|---|
| D1 | Quais cenários entram no radar? Leitura literal do enunciado: "escolher **um** dos circuitos de potência natural elevada… implemente **esse** circuito" → escolher UMA configuração LPNE e variar os **cabos** dela no radar, como no exemplo de 138 kV (uma geometria, 9 cabos). Leitura alternativa: todas as configurações × cabos. | Leitura literal. Escolher a configuração pelo critério de SIL (ex.: a que mais eleva a SIL mantendo circuito simples; 500CSH6 tem 8 cabos no Desafio2, bom para o radar; CSH7 tem 5; CSH2/CST4 só 3). Rodar as outras configurações como comparação secundária, se der tempo. Justificar a escolha com o notebook do professor. |
| D2 | Carregamento para (b) perfil e (c) perdas | Mesma potência para todos os cenários (SIL da linha original, ≈ 921 MW, fp = 1), para comparação justa; reportar também Ferranti em vazio (1/|A|) como nas aulas. |
| D3 | Item (f): local e fase do curto | Fase A, curto franco à terra no terminal aberto, pré-existente; dois sentidos de energização. |
| D4 | Equivalentes | Sem cargas e sem a linha (método do exemplo do professor) como principal; CSV do GitHub como sensibilidade. |
| D5 | Definição de P máxima e de perfil de tensão no radar | Seguir `cinco_criterios.md` (P_max = V²/(X·ℓ); perfil = regulação ΔV%), reportando também a versão com os equivalentes. |

## 2. Modelo (copiar o exemplo da pasta 10)

- Fonte AC3PH 408 248,29 V pico fase-terra, 60 Hz, Tstart = −1 s → equivalente LINERL3S (R0, L0, R+, L+; Length = 1 m) → disjuntor SWIT_3XT → linha LCC JMarti (4 trechos em transposição 1/6–1/3–1/3–1/6: 23,33 + 46,67 + 46,67 + 23,33 km, TRANSP entre trechos) → terminal aberto. Caso A = energização por Poços (Itajubá aberto); caso B = por Itajubá (Poços aberto). Os dois casos podem ficar no mesmo .atp, como no exemplo.
- LCC: mesmos ajustes do exemplo (ρ = 1000 Ω·m, JMarti 0,01 Hz, 8 décadas, 10 pontos/década, T real a 10 kHz, skin effect). Para-raios e flecha pela convenção já usada no T1 (`scripts/torres.py`).
- Δt = 2 µs; base 1 pu = 408 248 V. Solver `tpgigm` com `GNUDIR` (`scripts/atp_run.py`).
- Reaproveitar e copiar para `13_Trabalho2_resolucao/scripts/`: `atp_run.py`, `pl4.py`, `lcc_jmarti.py`, `torres.py`, `seq_params.py`, `prof_params.py`. Acrescentar a `torres.py` as geometrias que faltam (500CSH2, 500CST4, 500CSH6; CST3/CDV4/CSH7 já existem).

### Equivalentes de Thévenin — ATENÇÃO

O professor, no exemplo, calculou os equivalentes **sem cargas e sem a própria linha energizada** (Jaguara X1 = 60,8 Ω contra 46,8 Ω do CSV). O CSV do GitHub contém a linha 102–1503 na rede. O chat estimou o efeito (shunt aproximado):

| Barra | CSV `_semcargas` (com a linha) | Sem a linha (estimativa do chat) |
|---|---|---|
| Poços 102 | Z1 = 6,39 + j98,26 Ω; Z0 = 69,58 + j357,18 Ω; 2539 MVA | Z1 ≈ 7,4 + j119,7; Z0 ≈ 70,2 + j454,1; ≈ 2085 MVA |
| Itajubá 1503 | Z1 = 7,11 + j107,58 Ω; Z0 = 80,04 + j395,53 Ω; 2319 MVA | Z1 ≈ 10,9 + j166,6; Z0 ≈ 121,8 + j643,2; ≈ 1497 MVA |

Tarefa: escrever `equivalentes_sem_linha.py` que parte do `stb65_Yn_60Hz_semcargas.mat`, remove a LT 102–1503 de forma **exata** (série pelo bloco fora da diagonal Y[102,1503]; shunt pelos b1/b0 reais da linha do `stb-65.pdf`/`stb65.acp`, π-exato) e recalcula Z0/Z1 com a mesma rotina de `zcc_60hz.py`. Conferir: o bloco Y[102,1503] em sequências tem termos fora da diagonal < 1e-5 S (linha transposta) e Z série seq. 1 ≈ 3,12 + j49,02 Ω. A barra 102 conecta 101, 120 e 1503; a 1503 conecta 102, 104 e 1504, então a 102–1503 é o único circuito entre as duas.
**Caso principal = sem a linha** (método do exemplo do professor). **Sensibilidade = CSV como está.** Rodar (e) e (f) com os dois e reportar ambos (decisão D4).

## 3. Cenários (radar) — conforme D1

- Referência: linha atual do STB-65 (parâmetros do `stb-65.pdf`); calcular a SIL dela (≈ 921 MW).
- Leitura literal (default D1): escolher UMA configuração LPNE do `data/Desafio2` e usar todos os cabos dela como cenários do radar (500CSH6: 8 cabos; 500CSH7: 5; 500CSH2/500CST4: 3).
- Leitura ampla (comparação secundária): 500CSH2 (3) + 500CST4 (3) + 500CSH6 (8) + 500CSH7 (5) = 19 cenários. 500CDV4 (circuito duplo) só se a justificativa em DECISOES.md sustentar.
- Para cada cenário, validar o LCC: z1, y1, z0, y0 calculados pelo ATP (`.lis` ou `.pch`) contra o CSV do Desafio2. Diferença > 3 % → parar e relatar.

## 4. Critérios (defaults; as decisões finais ficam em DECISOES.md, seção 1b)

| Crit. | Grandeza | Como calcular | Direção |
|---|---|---|---|
| (a) Ampacidade | `Normal [A]` do Desafio2 (e MVA = √3·500·I) | tabela | maior melhor |
| (b) Perfil de tensão | regulação/ queda de tensão ao longo da linha e no terminal receptor, linha com fontes atrás dos equivalentes, transmitindo **P = 921 MW, fp = 1 (D2)**; reportar também o Ferranti em vazio | ABCD exato em Python + conferência com regime do ATP | menor desvio melhor |
| (c) Perdas | perdas Joule 3φ na mesma condição de (b) (D2), em MW e % | idem | menor melhor |
| (d) Potência máxima | P_max = V²/X da linha (definição de `cinco_criterios.md`); reportar também com os equivalentes em série (V²/(X_linha+X1_P+X1_I)) | Python | maior melhor |
| (e) Sobretensão de energização | pico máximo fase-terra (pu) no terminal aberto, pior instante de fechamento; varrer um ciclo (16,67–33,33 ms, passo 0,5 ms, 3 polos simultâneos, como no T1); energização por Poços **e** por Itajubá; o critério usa o pior dos dois lados | ATP em lote | menor melhor |
| (f) Energização com fase em curto | **D3:** curto fase-terra franco na **fase A no terminal aberto**, pré-existente (fechado em t < 0); mesma varredura; pico nas fases sãs no terminal aberto e na barra da fonte; dois lados | ATP em lote | menor melhor |

Também calcular e listar a SIL (critério informativo; o enunciado pede para escolher os cenários por ela). Se der tempo, (e) com dispersão de polos (estatístico) como sensibilidade.

Radar: 6 vértices (a)–(f), normalização min-max entre os cenários como em `lt138kv_polygon7.py`, critérios "menor melhor" invertidos, área em % do máximo teórico. Figura radar + barras ordenadas, igual ao exemplo. Fazer também a versão com os equivalentes do CSV (sensibilidade D4) e dizer se o vencedor muda.

## 5. Ordem de trabalho e pontos de parada

1. GitHub (seção 1) → registrar em `RESULTADOS.md`. Ler as fontes da seção 1b e escrever `DECISOES.md` → **parar e mostrar ao chat**.
2. Equivalentes sem a linha (seção 2) → **parar e mostrar ao chat** (`13_.../equivalentes.csv`).
3. Python analítico: SIL, (a)–(d) para todos os cenários → `criterios_regime.csv` → **parar e mostrar**.
4. LCCs dos cenários + validação contra Desafio2 → `validacao_lcc.csv`.
5. Montar o .atp base (copiar o do exemplo da pasta 10, trocando equivalentes e linha), rodar um cenário e conferir regime (Ferranti) contra o Python → **parar e mostrar**.
6. Lote (e) e (f), dois lados, todos os cenários → `transitorios.csv` (+ `.atp`/`.lis` do pior caso de cada cenário; figuras de forma de onda do pior caso).
7. Radar + barras → `radar_principal.png`, `radar_sensibilidade_csv.png`, `areas.csv`.

Armadilhas do T1 que valem aqui: `tpgigm` + `GNUDIR`; JMarti pode falhar em geometrias planas com 6 subcondutores (CSH6/CSH7) — se o terminal aberto em regime divergir do Python em mais de 2 %, rodar esse cenário em Bergeron e declarar.

## 6. Saídas e regras

- Trabalhar em `C:\ATP\work\T2\`; resultados em `13_Trabalho2_resolucao/` (criar), com `RESULTADOS.md` (diário: o que rodou, números, mudanças e por quê), CSVs, figuras PNG, scripts.
- Não alterar o material do professor (pastas 01–10).
- Número só entra no relatório se estiver em CSV gerado por script.
- Revisão: o chat confere recalculando a partir dos CSVs/.pl4 e registra em `13_.../VALIDACAO_*.md`; responda em `13_.../RESPOSTA_CLAUDE_CODE.md`.
