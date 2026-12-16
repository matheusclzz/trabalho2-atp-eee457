# HANDOFF — Trabalho 2 (EEE457, UFRJ 2026/2)

Escrito em 12/12/2026 para uma IA (ou pessoa) que não participou do trabalho e vai revisá-lo do zero. Leia este arquivo inteiro antes de abrir qualquer outro. Este repositório tem só o Trabalho 2 e é autocontido. O Trabalho 1 da mesma disciplina, que é citado em alguns arquivos (pasta `11_Trabalho1_resolucao`, `HANDOFF.md`, "convenção do T1"), está em https://github.com/matheusclzz/trabalho-atp-eee457. Para revisar o T2 não é preciso abri-lo: o que o T2 usa do T1 está copiado aqui e resumido na seção 6.

## 1. O que é o trabalho

**Enunciado** (`09_TRABALHO_2_Enunciado/00_POSTAGEM.txt`, entrega em 18/12/2026):
- calcular a potência natural (SIL) do circuito de 500 kV do grupo;
- usar esse valor para escolher circuitos de potência natural elevada;
- implementar no ATPDraw só o circuito, com tensão atrás de impedância nos dois terminais;
- avaliar seis critérios:
  - (a) ampacidade;
  - (b) perfil de tensão;
  - (c) perdas;
  - (d) potência máxima;
  - (e) sobretensão de energização;
  - (f) sobretensão de energização com uma fase em curto.

Em (e) e (f), a linha é energizada pelos dois terminais. Vence o cenário de maior área no radar dos critérios.

**Circuito do grupo:** LT 500 kV Poços de Caldas (barra 102) – Itajubá (barra 1503), 140 km, circuito simples do sistema-teste STB-65.

**Resultado:** **500CSH6 com 6×Bluejay** (SIL de 1 475 MW, 1,60 vez os 920,5 MW da linha atual).

**Entrega pronta** em `ENVIO_Trabalho2/`:
- relatório `.docx` e `.pdf` de 10 páginas;
- `LEIA-ME.txt`;
- anexo com os `.atp` e os CSVs.

**Pendência:** só os nomes do grupo na capa.

## 2. Como o trabalho foi feito (papéis)

- **Claude Code** (executor): montou e rodou as simulações no ATP por linha de comando, escreveu os scripts e o relatório.
- **Chat do claude.ai** (revisor): conferiu recalculando a partir dos CSVs e tomou as decisões de método em três rodadas, registradas em `13_Trabalho2_resolucao/VALIDACAO_T2.md`. As respostas do executor estão em `RESPOSTA_CLAUDE_CODE.md`.
- **Regra:** um número só entra no relatório se estiver num CSV gerado por script. O relatório (`scripts/relatorio_t2.js`) lê todos os números dos CSVs.

## 3. Ordem de leitura recomendada

1. `CLAUDE_T2.md`: instruções originais do T2 (plano, modelo, critérios, pontos de parada).
2. `13_Trabalho2_resolucao/DECISOES.md`: premissas D0–D7 (o que o enunciado não fixa) e as decisões finais do revisor, no fim do arquivo.
3. `13_Trabalho2_resolucao/RESULTADOS.md`: diário completo, em ordem cronológica: o que rodou, com que números, o que mudou e por quê.
4. `13_Trabalho2_resolucao/VALIDACAO_T2.md` e `RESPOSTA_CLAUDE_CODE.md`: as três rodadas de revisão.
5. `ENVIO_Trabalho2/Trabalho2_Desempenho_LT500_Pocos_Itajuba.pdf`: o relatório final.

## 4. Mapa dos arquivos do T2

| Onde | O quê |
|---|---|
| `09_TRABALHO_2_Enunciado/` | enunciado e exemplo de radar do professor |
| `10_Exemplo_Energizacao_SSimao_Jaguara/` | exemplo do professor; gabarito do modelo de (e)/(f) e do método dos equivalentes |
| `12_Aulas_Compensacao_Reativos_LT500_600km/` | aulas de 27/10 e notebook do professor (Pn original → alternativas LPNE) |
| `08_Github_da_disciplina/repo_EEE457/` | cópia do GitHub da disciplina (`data/Desafio2`, `sistema_teste/STB65_equivalentes`, `scripts/lt138kv_polygon7.py`, `intro_notebooks/cinco_criterios.md`) |
| `13_Trabalho2_resolucao/*.csv` | todos os resultados (ver a tabela da seção 5) |
| `13_Trabalho2_resolucao/cenarios/<cenário>/` | por cenário: `varredura.csv` (34 fechamentos), `resumo.csv`, `.atp`/`.lis`/`.png` do pior caso de (e) e (f). Sufixo `_csv` = equivalentes do CSV; `_2OPGW`/`_2EHS` = sensibilidade de para-raios |
| `13_Trabalho2_resolucao/scripts/` | todos os scripts (seção 6) |
| `13_Trabalho2_resolucao/figuras/`, `radar_*.png` | figuras do relatório |
| `ATP_work_essencial/T1/ana/stb65_3.atp` | rede STB-65 completa (do T1), fonte dos cartões da linha atual |
| `ATP_work_essencial/T2/` | arquivos de trabalho do ATP necessários para regenerar: `lcc/*.lin` (blocos JMarti de cada cenário), `eq/` (LINE CONSTANTS das LTs 102–1503 e 325–370), `base/` (regime da linha atual) |
| `13_Trabalho2_resolucao/atpdraw/` | **projetos ATPDraw do caso vencedor**, montados na interface a partir do `.acp` do exemplo do professor: `T2_CSH6_Bluejay_item_e.acp` (sem defeito) e `T2_CSH6_Bluejay_item_f.acp` (fase A em curto), cada um com a energização pelos dois terminais; `.atp` autocontido e `.lis` de cada um |
| `ENVIO_Trabalho2/` | o que vai para o professor |

## 5. Resultados principais (todos em CSV)

| Arquivo | Conteúdo |
|---|---|
| `sil_cenarios.csv` | SIL atual = 920,5 MW; SIL das configurações EPE de 500 kV |
| `equivalentes.csv` | equivalentes de Poços e Itajubá **sem a linha** (principal) e do CSV do GitHub (sensibilidade); validação com São Simão–Jaguara contra a Tabela 1 do professor (X a até 0,4 %) |
| `validacao_lcc.csv` | parâmetros por km dos LCC × Desafio2: seq. + a até 0,13 %; z0 com desvio sistemático (r0 +10 a +13 %, x0 −5 a −6 %) porque usamos os dois para-raios contínuos; com o cabo de aço seccionado o desvio cai a 2,3 % (`robustez_ehs.csv`) |
| `regime.csv` | Ferranti ATP × quadripolo exato em Python: desvio máximo de 0,31 % |
| `transitorios.csv` | (e) e (f) por cenário e por equivalente |
| `sens_z0.csv` | (e)/(f) com 3 conjuntos de para-raios; a ordem entre as configurações se mantém |
| `criterios_regime.csv` | (a)–(d) com P = 921 MW e fp = 0,92 |
| `areas.csv` | notas normalizadas e áreas do radar em 5 variantes |
| `carga_atp.csv` | (b) e (c) simulados no ATP com a linha carregada: Bergeron reproduz o Python (Vr 0,01 %, perdas 2 %); JMarti não resolve as perdas de 60 Hz |
| `robustez_*.csv` | (e)/(f) em Bergeron, com cabo de aço seccionado (`ehs`), fechamento de 0,1 ms (`fino`), outras fases e pontos da falta (`falta`) e Δt = 1 µs (`dt`); `robustez_radar.csv` resume o efeito de cada variante na escolha |
| `auditoria_*.csv` | conferências independentes do ATP: constantes de linha e regime com falta |
| `validacao_montador_ssj.csv`, `validacao_atpdraw.csv` | o script reproduz o exemplo do professor (0,026 pu) e os dois projetos do ATPDraw (0,024 pu no pico que define o critério; 0,080 pu nas demais fases, pelo ajuste JMarti próprio do ATPDraw) |
| `oscilacao_vencedor.csv` | oscilação de 137–139 Hz após o fechamento; sobretensão temporária em (f) de 1,63–1,74 pu |

**Leitura física:**
- As sobretensões crescem com a SIL: atual < CST4 ≈ CSH2 < CSH6 < CSH7.
- Os critérios de regime melhoram com a SIL.
- CSH6 Bluejay e CSH7 Bluejay empatam na ordem de eixos do enunciado (50,3 % contra 50,0 %). O empate é decidido pela área média sobre as 60 ordenações dos eixos, cuja forma fechada é [(Σs)² − Σs²]/30: dá 49,2 % contra 40,0 %.

## 6. Reproduzir (Windows)

1. **Ambiente do ATP** (os scripts usam caminhos fixos em `C:\ATP`, que não pode ter espaço nem acento):
   - Python 3.9+ com `numpy`, `scipy`, `pandas` e `matplotlib`;
   - extrair `01_Instalacao_ATP_programas_e_manual/atpmingw_2024.zip` em `C:\ATP\solver\` e `ATPDraw78p4 (2).zip` em `C:\ATP\ATPDraw\` (o ATPDraw é opcional; os scripts não usam a interface);
   - **armadilhas já resolvidas:**
     - pela linha de comando, o solver só acha o `STARTUP` com a variável `GNUDIR=C:\ATP\solver\` (o `atp_run.py` já define);
     - usar `tpgigm.exe` (o `tpbigm` também roda o T2, que é um circuito pequeno);
     - os `.pl4` são lidos em Python por `scripts/pl4.py` (formato com NOPISA = 0), então o PlotXY não é necessário.
2. **Arquivos de trabalho:** copiar `ATP_work_essencial\` para `C:\ATP\work\`. Os scripts do T2 leem:
   - `C:\ATP\work\T1\ana\stb65_3.atp`: rede STB-65 completa, da qual se extraem os cartões JMarti da LT 102–1503 atual e as geometrias das LTs 102–1503 e 325–370. Vem do T1 e foi copiada aqui;
   - `C:\ATP\work\T2\lcc\*.lin`.
3. **GitHub do professor:** `git clone https://github.com/acslima/EEE457 C:\ATP\work\T2\gh\EEE457`. Os scripts leem o `.mat`, o `Desafio2` e o `condutores-caa.csv` desse caminho. Alternativa: copiar `08_Github_da_disciplina/repo_EEE457` para lá.
4. **Rodar, em `13_Trabalho2_resolucao/scripts/`, nesta ordem:**
   - `python sil_cenarios.py`
   - `python equivalentes_sem_linha.py`
   - `python lpne_lcc.py` (gera os `.lin` e o `validacao_lcc.csv`; ~1 min)
   - `python regime_t2.py`
   - `python rodar_t2.py atual` e `python rodar_t2.py <cenário>` para cada `.lin`, com e sem `--eq com_linha_CSV` (cada cenário: 68 simulações em ~10 s; os `.pl4` vão para `C:\ATP\work\T2\runs`)
   - `python consolidar_transitorios.py`
   - `python sens_z0.py`
   - `python robustez.py dt|falta|ehs|bergeron|fino` (o `fino` leva ~20 min) e `python auditoria_linha.py`
   - `python criterios_regime.py`
   - `python radar_t2.py`
   - `python medir_oscilacao.py`
   - `python figuras_relatorio.py`
   - relatório: `node relatorio_t2.js` (precisa do pacote npm `docx`)
   - `python montar_envio.py`
5. Os `.atp` do anexo (`ENVIO_Trabalho2/Anexo_simulacoes_ATP/cenarios/*/pior_*.atp`) são autocontidos: `tpgigm.exe both pior_f.atp s -R`.

## 7. Modelo (resumo)

- **Igual ao exemplo do professor:** AC3PH 408 248,29 V de pico, Tstart = −1 s → LINERL3S (equivalente seq. 0/+, comprimento 1 m) → SWIT_3XT → LT LCC JMarti em 4 trechos (23,33 + 46,67 + 46,67 + 23,33 km, transposição ABC/BCA/CAB/ABC) → terminal aberto.
- **Dois casos no mesmo arquivo:** A energiza por Poços (nós `APOCS` → `AIABR` aberto); B energiza por Itajubá (`BITAJ` → `BPABR` aberto).
- **Δt = 2 µs; Tmax = 200 ms.**
- **Varredura:** 34 fechamentos de 16,67 a 33,17 ms, com 3 polos simultâneos.
- **Item (f):** fase A em curto franco no terminal aberto desde t = −1 s.

## 8. O que um revisor pode atacar (sugestões)

- **Premissas** (DECISOES.md): carga de 921 MW com fp 0,92; curto no terminal aberto; 3 polos simultâneos; equivalentes sem a linha. Todas declaradas, mas discutíveis.
- **Convenção do T1:** para-raios (1 OPGW + 1 EHS) e flecha (80 % da do condutor) seguem o STB-65 do professor (`scripts/torres.py`, `lpne_lcc.py`).
- **Sequência zero dos LCC (z0):** caso principal com os dois para-raios contínuos; a EPE parece usar o cabo de aço seccionado (sensibilidade em `robustez_ehs.csv`).
- **Cabos dentro de uma torre:** (e) e (f) quase não variam entre os cabos de uma mesma torre (< 0,03 pu), e a escolha do cabo vem só dos critérios de regime.
- **Radar sensível à ordem dos eixos:** o vencedor depende da métrica de desempate. Na ordem do enunciado, com os equivalentes do CSV, ganha a CSH7 Bluejay.
- **Sem dispositivos de proteção:** não há resistor de pré-inserção nem para-raios ZnO; os valores servem para comparar, não para projetar.
- **Nunca rodado:** dispersão de polos (estatístico). O curto em outras fases e pontos da linha está em `robustez_falta.csv`.
