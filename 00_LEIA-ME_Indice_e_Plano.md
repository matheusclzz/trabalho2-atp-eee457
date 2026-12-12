# Trabalho ATP — Transmissão de Energia Elétrica 2026/2 (Prof. Antonio Carlos S. de Lima)

Organizado em 11/12/2026. As pastas estão numeradas na ordem em que o professor postou no Classroom. Cada pasta tem um `00_POSTAGEM.txt` com o texto do post (ou o título original da pasta, quando o post não tinha texto).

## Prazos (Classroom)

- **Trabalho 1 — "Trabalho de Transitórios"**: quarta, 16/12, 23:59
- **Trabalho 2 — "Análise de desempenho transitório e em regime permanente de um circuito de 500kV"**: sexta, 18/12, 23:59
- Há 1 comentário do professor na atividade "Trabalho de Transitórios" que ainda não foi lido. Vale abrir.

## O que tem em cada pasta

| Pasta | Postado em | O que é | Papel no trabalho |
|---|---|---|---|
| 01_Instalacao_ATP_programas_e_manual | antes de 19/11 | ATPDraw 7.8 (p1 e p4), solver atpmingw 2024 (tpbigm/tpgigm), manual 7.8, guia "how to run ATP" | Instalação. Usar ATPDraw 7.8p4 (mais novo) |
| 02_Script_instalacao_ATP | 19/11 | Script Python do professor que monta `C:\ATP` e configura o ATPDraw | Instalação (atenção: exige pasta PlotXY, que não veio no material) |
| 03_Exercicio_Energizacao_e_Desequilibrio_LT230 | 19/11 | enelts/enelts1/enelts2: LT 230 kV, energização e transposição real | Exercício: fechar disjuntor em t = −1, ler o .lis, tirar tensões fase-neutro e componentes de sequência. Técnica reaproveitada nos dois trabalhos |
| 04_Exercicio_Compensacao_LT500_600km | 24/11 | cmpns01 (4×Rail, 100% shunt + 60% série) e cmpns02 (6×Rail, 100%/100%, carga 1,5 Pc) | Exercício (prazo era 01/12). Conceitos de LPNE e compensação |
| 05_Sistema_Teste_STB65 | 24/11 | stb65_1.acp (rede completa 65 barras) + stb-65.pdf (unifilar, parâmetros por km, configurações de torre) | Base dos dois trabalhos |
| 06_TRABALHO_1_Enunciado | 01/12 | Enunciado do Trabalho 1 | **Trabalho 1** |
| 07_Aula_01-12_arquivos_da_Ana_Trabalho1_feito_em_sala | 01/12 | Arquivos da Ana Clara feitos na aula em que o professor montou o Trabalho 1 | Ponto de partida do Trabalho 1 |
| 08_Github_da_disciplina | 02/12 | Post do GitHub + cópia do repositório `acslima/EEE457` (pasta `repo_EEE457`) | CSV de impedâncias das barras, tabelas EPE, script do gráfico radar |
| 09_TRABALHO_2_Enunciado | 02/12 | Enunciado do Trabalho 2 + exemplo de gráfico radar (`fig_radar_bars.pdf`) | **Trabalho 2** |
| 10_Exemplo_Energizacao_SSimao_Jaguara | 09/12 | Exemplo completo do professor: energização da LT 500 kV S. Simão–Jaguara pelos dois terminais | Modelo/gabarito dos itens (e) e (f) do Trabalho 2 |

Duplicatas: `01/enelts.acp` = `03/enelts.acp` e `05/stb65_1.acp` = `07/stb65_1.acp` (arquivos idênticos). O `repo_EEE457.zip` na pasta 08 é só o pacote que já foi extraído e pode ser apagado.

Arquivos da Ana (pasta 07): stb65_1 é o sistema original. stb65_2 reorganiza a LT Ibiúna–Bateias. stb65_3 acrescenta um disjuntor (energização do 2º circuito). stb65_4 acrescenta chave + resistor (curto no meio da linha).

## Trabalho 1 — o que o professor quer

Sistema STB-65 completo. Grupos de até 3. Circuito Ibiúna (122) – Bateias (895), 500 kV, 330 km, dois circuitos (no STB: 500CST3 com 4×Gannet, SIL ≈ 1060 MW). Os dois circuitos ficam no mesmo corredor, com 40 m entre os eixos das torres. Para capturar o acoplamento mútuo, eles precisam estar no mesmo LCC de 6 fases.

- **A** — transposição dos dois circuitos no mesmo sentido.
  - I. Com um circuito em operação, energizar o segundo.
  - II. Curto no meio da linha, eliminado em 100 ms pela abertura dos disjuntores dos dois terminais. Obter as tensões nos terminais durante a abertura e as tensões induzidas no circuito sem defeito.
- **B** — ciclos de transposição distintos entre os circuitos. Repetir I e II.
- **C** — circuito duplo (torre 500CDV4) no lugar dos dois circuitos lado a lado. Refazer A e B.
- **D** — trocar os circuitos de A por dois circuitos com 6 condutores por fase e elevada potência natural (LPNE, ex.: 500CSH7 6×Rail, SIL ≈ 1690 MW). Repetir A.

## Trabalho 2 — o que o professor quer

Cada grupo tem um circuito de 500 kV do STB-65 (escolhido em sala ou sorteado; Ibiúna–Bateias está fora). Etapas:

1. Calcular a potência natural (SIL) do circuito atual.
2. Usar esse valor para escolher circuitos de potência natural elevada (configurações EPE com SIL maior: 500CSH2/CST4/CDV4 ≈ 1200 MW, 500CSH6 ≈ 1460 MW, 500CSH7 ≈ 1690 MW, com variações de condutor).
3. Montar no ATPDraw só o circuito: fonte + impedância equivalente de Thévenin (seq. + e 0, do CSV `repo_EEE457/sistema_teste/STB65_equivalentes/stb65_Zcc_60Hz_semcargas.csv`) em cada terminal + a linha. O modelo é exatamente o do exemplo da pasta 10 (LINERL3S com comprimento 1 m + LCC JMarti + SWIT_3XT).
4. Avaliar seis critérios: (a) ampacidade em regime, (b) perfil de tensão, (c) perdas, (d) potência máxima, (e) sobretensão de energização, (f) sobretensão de energização com uma fase em curto. Em (e) e (f), energizar pelos dois terminais.
5. Normalizar os critérios e montar o polígono (radar). O cenário vencedor é o que tem a maior área, igual à figura de exemplo (script de referência: `repo_EEE457/scripts/lt138kv_polygon7.py`, com normalização min-max e critérios "menor é melhor" invertidos).

SIL dos circuitos de 500 kV do STB-65 (a partir de x1 e b1 por km do stb-65.pdf):

| Circuito | L (km) | SIL (MW) |
|---|---|---|
| 100–101 Marimbondo–Araraquara (2 circ.) | 195 | 922 |
| 100–210 Marimbondo–Itumbiara | 210 | 931 |
| 100–535 Marimbondo–Água Vermelha | 170 | 922 |
| 101–102 Araraquara–P. Caldas | 175 | 921 |
| 101–103 Araraquara–Campinas | 170 | 921 |
| 102–1503 P. Caldas–Itajubá | 140 | 921 |
| 103–104 Campinas–C. Paulista | 225 | 924 |
| 103–122 Campinas–Ibiúna (2 circ.) | 110 | 918 |
| 104–1503 C. Paulista–Itajubá | 55 | 920 |
| 210–233 Itumbiara–Samambaia | 295 | 944 |
| 210–320 Itumbiara–Emborcação | 135 | 880 |
| 210–370 Itumbiara–S. Simão | 165 | 921 |
| 233–320 Samambaia–Emborcação | 285 | 943 |
| 320–360 Emborcação–Nova Ponte | 85 | 888 |
| 325–360 Jaguara–Nova Ponte | 105 | 888 |
| 325–370 Jaguara–S. Simão (exemplo do professor) | 345 | 931 |
| 370–535 S. Simão–Água Vermelha | 95 | 903 |
| 500 kV Sul (824…1060) | 11–340 | 1031–1132 |

Pontos ambíguos para confirmar com o professor (ou decidir e declarar no relatório):

- Quais cenários entram no radar: todas as configurações LPNE × condutores, ou só os condutores da configuração escolhida.
- Em que carregamento avaliar (b) perfil de tensão e (c) perdas (na SIL do circuito original? no fluxo do caso base?).
- Em (f): onde fica o curto (terminal aberto, terminal energizado ou meio da linha) e em qual fase.
- Equivalentes: o CSV do GitHub foi calculado com a própria linha na rede (Jaguara: X1 = 46,8 Ω). No exemplo do professor, a linha energizada foi retirada antes do cálculo (X1 = 60,8 Ω). O enunciado manda usar o CSV, mas a diferença muda as sobretensões. Dá para recalcular "sem a linha" a partir da matriz `stb65_Yn_60Hz_semcargas.mat` em Python.

## Como o Claude Code entra no ATP

- O ATPDraw é interface gráfica e o `.acp` é binário, então o Claude Code não edita o desenho diretamente. O manual (seção 7.9) prevê exportar/importar o projeto em XML, mas com suporte parcial. É preciso testar.
- O caminho robusto é este: o ATPDraw gera o arquivo `.atp` (texto, formato de cartões) com F2 / "Make ATP file". O Claude Code copia esse `.atp`, troca parâmetros (configuração da torre, condutor, terminal energizado, fase em curto, instante de fechamento) e roda o solver `tpbigm.exe` pela linha de comando, em lote. Depois lê o `.lis` (fasores de regime, máximos) e o `.pl4` (formas de onda) em Python, calcula sequências, critérios e áreas, e gera gráficos e tabelas.
- Os critérios (a)–(d) também podem ser calculados analiticamente em Python (modelo π exato/ABCD com os equivalentes) e conferidos contra o regime permanente do ATP.
- Alternativa dentro do próprio ATPDraw: variação sistemática/estatística de chaves e `$PARAMETER` (manual, seções 5.9 e 6.6).

## Preparação do ambiente (Windows)

- Instalar em `C:\ATP` (o caminho não pode ter espaços nem acentos; esta pasta do OneDrive tem os dois, então as simulações devem rodar em `C:\ATP\work`).
- O script do professor exige `ATPDraw/`, `solver/`, `PlotXY/` e `benchmarks_ATP/`. Só os dois primeiros vieram no material. Falta baixar o PlotXY, ou adaptar a pasta, porque o ATPDraw 7.8 tem plotagem embutida e o Python lê o `.pl4`.
- Primeiro teste: abrir o exemplo da pasta 10 e reproduzir 2,26 pu (energização por S. Simão) e 2,57 pu (por Jaguara). Se bater, a cadeia ATPDraw → solver → leitura de resultados está validada.

## Cronograma sugerido

| Dia | Atividade |
|---|---|
| Sex 11 / Sáb 12 | Instalar ATP, validar com o exemplo S. Simão–Jaguara, abrir arquivos da Ana, ler o comentário pendente |
| Sáb 12 – Seg 14 | Trabalho 1: A (I e II), B, C, D; pipeline .atp → solver → Python |
| Ter 15 – Qua 16 | Fechar e entregar Trabalho 1 (prazo 16/12 23:59). Em paralelo, pré-cálculos do Trabalho 2 (SIL, candidatos LPNE, critérios a–d analíticos) |
| Qua 16 – Sex 18 | Trabalho 2: modelo com equivalentes, energizações (e)/(f) pelos dois lados, radar, relatório (prazo 18/12 23:59) |
