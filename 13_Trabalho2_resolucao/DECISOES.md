# DECISÕES — Trabalho 2 (LT 500 kV Poços de Caldas 102 – Itajubá 1503, 140 km)

Escrito pelo Claude Code em 12/12/2026 (passo 1 do `CLAUDE_T2.md`). **Ponto de parada: o chat revisa antes do lote.**
Números citados aqui vêm de `sil_cenarios.csv` (gerado por `scripts/sil_cenarios.py`).

## D0. Dados de partida

- Linha atual: `stb-65.pdf`, tabela "Parameters per kilometre (1/3)", linha 102–1503: r1 = 0,01964 Ω/km, x1 = 0,34107 Ω/km, b1 = 4,62429 µS/km; r0 = 0,19643, x0 = 1,53571 Ω/km. Torre F2 (A52), 3×Rail; o próprio PDF classifica a torre como hipótese (H) e aponta desvio de R1 de 15,8 % ("exige revisão").
- **SIL atual = 920,5 MW** (Zc = 271,6 Ω; `sil_cenarios.csv`, linha 0). Confere com os ≈ 921 MW do índice.
- Candidatos LPNE (Desafio2, Tables 4-17 a 4-23): CSH2, CST4 e CDV4 ≈ 1200–1210 MW (×1,30); **CSH6 1459–1475 MW (×1,59)**; CSH7 1680–1699 MW (×1,83). A CSH1 (≈ 1010 MW, ×1,10) não é LPNE.

## D1. Cenários do radar

**Decisão:** o radar principal usa **uma configuração, a 500CSH6, com os 8 cabos do Desafio2** (Gannet, Starling, Drake, Tern, Ruddy, Rail, Ortolan, Bluejay). O radar secundário (leitura ampla) usa todas as configurações LPNE de circuito simples: CSH2 (3), CST4 (3), CSH6 (8) e CSH7 (5), 19 cenários, mais a linha atual como referência.

**Fontes:** o enunciado ("escolher **um** dos circuitos de potência natural elevada. Implemente **esse** circuito"); `lt138kv_polygon7.py` (uma geometria, 9 cabos); notebook `12_.../01_exercicio_lina_longa.ipynb`, em que o professor parte da 500CSH1 e testa como alternativas LPNE só a CSH2 e a **CSH6 (6×Rail)**; `04_.../cmpns02` (6×Rail como solução LPNE).

**Justificativa:** a CSH6 está no próprio raciocínio do professor. Ela eleva a SIL em cerca de 59 % sem passar para circuito duplo e mantém a disposição horizontal da torre atual. Com 8 cabos, é a configuração que dá mais pontos ao radar (CSH7 tem 5; CSH2 e CST4, 3). A CSH7 ficou fora do principal porque no T1 o JMarti dela falhou e precisou de Bergeron. A CDV4 também, porque é circuito duplo e o grupo tem circuito simples.

**Riscos declarados (o chat deve olhar):**
1. Dentro da CSH6 a geometria é fixa. Zc varia só 1,1 % entre cabos (169,5–171,4 Ω), então (e) e (f) devem diferir pouco, talvez abaixo da resolução da varredura de fechamento. A normalização min-max amplia diferenças desse tamanho. Se a faixa de (e) ou (f) entre os 8 cabos ficar abaixo de 0,02 pu, isso será declarado: esses vértices não discriminam, e o radar amplo passa a ser o resultado mais informativo.
2. Ampacidade: 6 dos 8 cabos da CSH6 estão saturados em 4000 A na tabela. Na prática, o vértice (a) só separa Gannet (3640 A) e Starling (3800 A).

## D2. Carregamento para (b) perfil e (c) perdas

**Decisão:** a mesma carga para todos os cenários: **P = 921 MW (a SIL da linha atual), fp = 0,92 indutivo**. Sensibilidade com fp = 1.

**Fontes:** `lt138kv_polygon7.py` (`DEFAULTS`: P e fp fixos para todos os cabos, fp = 0,92); `cinco_criterios.md`.

**Justificativa:** carga fixa é o método do professor e torna a comparação justa. A SIL atual liga o critério ao enunciado ("use esse valor"). Divirjo do default do chat (fp = 1) por um motivo concreto: com fp = 1, o ΔV% de `cinco_criterios.md` vira I·R·ℓ/(V/√3), proporcional às perdas. O radar contaria R duas vezes e o vértice (b) não traria informação nova. Com fp = 0,92, X também entra no perfil.

Grandezas:
- (b) principal: ΔV% pela fórmula de `cinco_criterios.md`. Complementares: regulação pelo quadripolo exato, (|Vs|/|A| − |Vr|)/|Vr|, Ferranti em vazio 1/|A| (como nas aulas de 27/10) e conferência com o regime do ATP.
- (c) principal: 3·I²·r1·ℓ, em MW e em %. Complementar: Ps − Pr pelo quadripolo exato.

## D3. Item (f): local e tipo do curto

**Decisão:** curto fase-terra franco na **fase A, no terminal aberto**, já presente antes do fechamento (chave fechada em t < 0). Energização pelos dois lados, com a mesma varredura de (e). Grandeza: pico máximo nas fases sãs (B e C), no terminal aberto e na barra da fonte. O critério usa o pior valor entre os dois lados.

**Fonte:** não há definição no enunciado nem nos exemplos (pasta 10 e T1). **Premissa** (default do chat): fechar sobre falta no terminal remoto é o caso clássico de energização sob defeito. Se sobrar tempo, rodo como sensibilidade o curto no meio da linha.

## D4. Equivalentes

**Decisão:** o caso principal usa equivalentes **sem cargas e sem a LT 102–1503**. Eles são calculados a partir de `stb65_Yn_60Hz_semcargas.mat`, com a linha removida de forma exata (série pelo bloco Y[102,1503] e shunt π-exato com os b1/b0 do `stb-65.pdf`) e Z0/Z1 obtidos pela rotina de `zcc_60hz.py`. Sensibilidade: CSV `stb65_Zcc_60Hz_semcargas.csv` como está.

**Fonte:** `10_.../Energizacao_LT500_SSimao_Jaguara.pdf`, seção 2: "retirada das cargas…; retirada da LT L020 C1, que é o circuito energizado".

**Justificativa:** é o método do professor no exemplo que serve de gabarito para (e) e (f). As cargas já não entram, porque o arquivo é `_semcargas`, e a 102–1503 é o único circuito entre as duas barras, como no exemplo.

## D5. P máxima e perfil no radar

**Decisão:** P_max = V²/(x1·ℓ), como em `cinco_criterios.md`. Reporto também V²/(X_linha + X1,Poços + X1,Itajubá). Perfil conforme D2.

## D6. Varredura de (e)

**Decisão:** 3 polos simultâneos, fechamento de 16,67 a 33,33 ms em passo de 0,5 ms (34 instantes), dois lados. Grandeza: pico máximo fase-terra no terminal aberto, no pior instante. O critério usa o pior lado. Δt = 2 µs, Tmax = 60 ms após o último fechamento. **Fonte:** convenção do T1 e exemplo da pasta 10, que fecha em 16,6667 ms.

## D7. Modelo da linha

**Decisão:** LCC JMarti com os ajustes do exemplo: ρ = 1000 Ω·m, 0,01 Hz, 8 décadas, 10 pontos por década, T real a 10 kHz, efeito pelicular. Transposição 1/6–1/3–1/3–1/6 (23,33 + 46,67 + 46,67 + 23,33 km). Para-raios e flecha pela convenção do T1 (`torres.py`). Geometria da CSH6 a ler da EPE-DEE-NT-012 (Fig. 4-20).

**Critério de validação:** z1, y1, z0 e y0 do LCC devem ficar a menos de 3 % do Desafio2. Se o Ferranti do ATP divergir mais de 2 % do Python, o cenário passa a Bergeron e isso é declarado.

---

## Revisão do chat (VALIDACAO_T2.md, rodada 1, 12/12/2026): decisões finais

- **D1 (mudou):** o radar **principal é o amplo**, com 19 cenários LPNE (CSH2 ×3, CST4 ×3, CSH6 ×8, CSH7 ×5). A SIL atual (920,5 MW) define os candidatos, que são as configurações com SIL ≥ 1,3 × a atual. O radar da CSH6 (8 cabos) fica **secundário** e é normalizado pelo min-max do **conjunto amplo**. Motivo: dentro da CSH6, (e) varia 0,010 pu e (f) 0,025 pu (`transitorios.csv`), e o min-max só dos 8 cabos escolheria o vencedor por ruído. No relatório: dentro de uma mesma geometria, (e) e (f) não discriminam os cabos.
- **D2:** aprovada (921 MW, fp = 0,92; fonte: `DEFAULTS` do `lt138kv_polygon7.py`; sensibilidade com fp = 1).
- **D3:** aprovada como premissa declarada.
- **D4 a D7:** aprovadas.
- **Desvio de z0 (r0 +12 %, x0 −5 %):** aceito, com a condição de rodar (f) com 2 OPGW e com 2 EHS, só com os equivalentes principais. Se a ordem CST4 < CSH2 < CSH6 < CSH7 mudar, parar.
- **Linha atual:** fica **fora da normalização**. Aparece na tabela de critérios e no radar como contorno tracejado de referência, na escala dos candidatos, cortado em [0, 1].
- **Relatório:** os valores de (e) e (f) foram simulados sem resistor de pré-inserção e sem para-raios de ZnO, como no exemplo do professor. Servem para comparar as alternativas, não para dimensionar o projeto.

---

## Auditoria de 15/12/2026: correções às decisões

- **z0 (corrige a D7 e a revisão acima):** a EPE **especifica** os para-raios (seção 3.5 e Anexo 6.1 da NT: OPGW 13,3 mm, 0,698 Ω/km; aço EAR 3/8", 4,1889 Ω/km) e o solo (1000 Ω·m). São os mesmos que usamos. O desvio de r0 (+12 %) e x0 (−5 %) vem de considerarmos o cabo de aço contínuo. Com ele seccionado, r0 e x0 ficam a até 2,3 % da EPE nos 19 cenários (`robustez_ehs.csv`). O caso principal continua com os dois para-raios contínuos, como no exemplo do professor; o seccionado é sensibilidade.
- **Linha atual do STB-65:** os cartões F2 (102–1503) usam para-raios segmentados (ISEG = 1). Por isso z0 ≈ 0,198 + j1,537 Ω/km na matriz do professor. Não é "z0 da tabela", como estava no diário de 12/12.
- **Vencedor:** na ordem de eixos do enunciado, CSH6 Bluejay e CSH7 Bluejay empatam na prática, e quem fica em primeiro muda com a hipótese (ver `robustez_radar.csv`). O critério de desempate (área média nas 60 ordens dos eixos) está mantido.
