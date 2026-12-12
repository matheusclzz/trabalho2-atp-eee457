# VALIDAÇÃO — Trabalho 2 (revisor: chat) — 12/12/2026, rodada 1

Escopo: DECISOES.md (D0–D7), equivalentes.csv, sil_cenarios.csv, validacao_lcc.csv, regime.csv, transitorios.csv, RESULTADOS.md até o lote (e)/(f).

## Conferências independentes

1. **Equivalentes sem a LT 102–1503.** Antes de receber o arquivo, o chat estimou pela Yn (shunt aproximado): Poços Z1 ≈ 7,38 + j119,7 Ω; Itajubá Z1 ≈ 10,91 + j166,6 Ω; série seq. 1 da linha = 3,122 + j49,016 Ω. O equivalentes.csv dá 7,388 + j119,764 e 10,919 + j166,705 Ω: **confere**. Z0 difere da estimativa do chat (que chutou b0); vale o do CSV, porque o shunt dele é exato. A validação S. Simão–Jaguara contra a Tabela 1 do professor confere: X1 30,96/30,964 e 60,51/60,756 Ω; X0 26,38/26,365 e 60,20/60,022 Ω (≤ 0,4 %); R1 de Jaguara 1,884/1,913 Ω (1,5 %, irrelevante). **OK.**
2. **SIL atual** = 500²/√(0,34107/4,62429e-6) = 920,5 MW. **OK.**
3. **Ferranti da linha atual à mão:** βℓ = 140·√(0,34107·4,62429e-6) = 0,1758 rad → 1/cos βℓ = 1,0156 (sem perdas), contra 1/|A| = 1,0165 no regime.csv. **OK.** regime.csv: 80 linhas, desvio ATP × Python máximo de 0,306 %. **OK.**
4. **transitorios.csv:** recalculei as faixas por configuração e equivalente; batem com a tabela do RESULTADOS.md (CSH6 sem linha: e 2,410–2,421, f 3,344–3,369; CSH7: e 2,521–2,523, f 3,516–3,520; CST4: e 2,229–2,232, f 3,240–3,247; CSH2: e 2,269–2,312, f 3,265–3,303). **OK.**
5. **Coerência física:** sobretensão crescente com a SIL (Zc menor e mais capacitância contra a mesma fonte fraca); pior lado Itajubá (Scc ≈ 1 500 MVA contra 2 080 MVA em Poços) nos LPNE; (f) > (e) com Z0/Z1 ≈ 3,8 nos equivalentes. Tudo coerente.

## Respostas às perguntas

**(a) D1 — muda.** O radar **principal passa a ser o amplo**: 19 cenários LPNE (CSH2, CST4, CSH6, CSH7). A SIL da linha atual (920,5 MW) é usada para definir o conjunto de candidatos: todas as configurações com SIL ≥ 1,3 × a atual. O radar escolhe o circuito: é o "escolher um dos circuitos de potência natural elevada" do enunciado. O radar da CSH6 (8 cabos) fica como **secundário**, com uma regra: **normalizar pelo mínimo e máximo do conjunto amplo, não pelos 8 cabos**, para que 0,01 pu continue valendo 0,01 pu. Declarar no texto que, dentro de uma geometria, (e) e (f) não discriminam os cabos.
**D2 — aprovada** (921 MW, fp = 0,92, sensibilidade com fp = 1). O argumento de não contar R duas vezes é bom; citar o DEFAULTS do lt138kv_polygon7.py como fonte.
**D3 — aprovada** como premissa declarada. O curto no meio da linha só se sobrar tempo.
D4–D7 aprovadas como estão.

**(b) Desvio de z0 — aceito, com uma condição.** É sistemático (mesmo sinal e tamanho em todos os cenários) e vem de uma informação que a EPE não dá (para-raios). Afeta pouco a comparação entre cenários. Mas (f) é o critério mais sensível a z0, então rodar **uma sensibilidade barata**: (f) em CST4 Rail e CSH7 Rail (extremos do ranking) com 2 OPGW e com 2 EHS, só com os equivalentes principais. Se a ordem CST4 < CSH2 < CSH6 < CSH7 em (f) se mantiver, declarar no relatório e seguir. Se inverter, parar e avisar.

**(c) Linha atual — fora da normalização.** Ela não é candidata (o enunciado manda escolher entre os circuitos de potência natural elevada). Se entrasse no min-max, comprimiria (e)/(f) e (a) dos candidatos. Mostrar a linha atual na tabela de critérios e, no radar, como contorno tracejado de referência, na mesma escala, cortado em [0, 1], com a observação na legenda.

## Observações para o relatório
- Sobretensões de 2,2–2,5 pu (e) e 3,2–3,5 pu (f) estão sem resistor de pré-inserção e sem para-raios, como no exemplo do professor. Dizer isso explicitamente: são valores de comparação, não de projeto.
- O conflito do radar é real: os LPNE ganham em SIL, P máxima, perdas e ampacidade e perdem em (e)/(f). Esse é o ponto da análise (como o custo no exemplo de 138 kV).

## Próximo ponto de parada
Depois de criterios_regime.csv + sensibilidade de z0 em (f) + os dois radares (principal amplo e secundário CSH6 com normalização do conjunto amplo).

---

# VALIDAÇÃO — rodada 2 (12/12/2026, 19:50)

Escopo: RESPOSTA_CLAUDE_CODE.md, sens_z0.csv, criterios_regime.csv, areas.csv, radar_principal.png.

## Conferências
1. **sens_z0.csv:** (f) com Rail nas 4 configurações e 3 conjuntos de para-raios; ordem CST4 < CSH2 < CSH6 < CSH7 mantida, variação ≤ 0,02 pu. Condição da rodada 1 cumprida. **OK.**
2. **Área na ordem do enunciado** (6 eixos a uniformes; área/área_max = Σ sᵢ·sᵢ₊₁ / 6), recalculada a partir dos scores de areas.csv: CSH6 Bluejay = (0,6997 + 0,6997 + 0,5498 + 0,2074 + 0,2364 + 0,6266)/6 = 50,33 %; CSH7 Bluejay = 3,0007/6 = 50,01 %. **Confere.**
3. **Área média sobre as 60 ordenações:** tem forma fechada. Em média sobre as ordens cíclicas, cada par de eixos é vizinho com a mesma probabilidade, então média = Σ_{i<j} sᵢsⱼ / 15 = [(Σs)² − Σs²] / 30. CSH6 Bluejay: Σs = 4,2533, Σs² = 3,3268 → 49,21 %. CSH7 Bluejay: Σs = 4,0007, Σs² = 4,0000 → 40,02 %. **Confere** com 49,2/40,0. A forma fechada também explica o resultado: a métrica independente de ordem premia o equilíbrio entre critérios e penaliza notas zero. A CSH7 tem 0 em (e) e (f).
4. Radar principal: legível, a linha atual aparece tracejada e o ótimo é destacado. Detalhe cosmético: o rótulo "(a) Ampacidade" fica sobre a linha do eixo; afastar o rótulo.

## Decisão sobre o resultado
**De acordo: declarar a 500CSH6 6×Bluejay** como resultado. Justificativa para o relatório:
- Na ordem de eixos do enunciado, CSH6 Bluejay e CSH7 Bluejay empatam (50,3 contra 50,0 %): 0,3 ponto, abaixo do efeito de premissas que não se controlam (equivalentes, que invertem a ordem; fp).
- O desempate usa a área média sobre todas as ordenações dos eixos, = Σ_{i<j} sᵢsⱼ/15. Nela a CSH6 Bluejay vence com folga (49,2 contra 40,0 %, e 50,0 contra 40,0 % com os equivalentes do CSV). Vence também com fp = 1. São 4 de 5 variantes.
- Leitura física: a CSH7 maximiza os critérios de regime ao custo das maiores sobretensões (2,52 pu em (e) e 3,52 pu em (f)). A CSH6 Bluejay é o compromisso: SIL 1475 MW (×1,60 da atual), menores perdas do conjunto (empatada com a CSH7 Bluejay, mesmo r1) e cerca de 0,11 pu a menos em (e) e 0,18 pu a menos em (f) que a CSH7.
- Mostrar no relatório: tabela de áreas (ordem do enunciado, CSV, fp = 1, média das ordens) para os 5 primeiros.

## Ponto novo — P máxima "com equivalentes"
A coluna `d_Pmax_com_eq_principal_MW` dá 748 MW para a linha atual e 788–1056 MW nos candidatos, **abaixo ou perto da própria carga de 921 MW usada em (b) e (c)**. Somar X1_Poços + X_linha + X1_Itajubá trata os dois equivalentes de curto-circuito como fontes independentes em série. Mas cada equivalente já inclui os caminhos pelo resto da rede, e as duas barras são ligadas por eles. Esse número não é o limite de transmissão. **Não usar no radar nem apresentar como potência máxima.** Opções: (i) retirar do relatório; ou (ii) citar numa nota, como limite conservador do circuito isolado do modelo ATP, explicando a limitação. Recomendo (i). O vértice (d) continua V²/(x1·ℓ) (cinco_criterios.md).

## Próximos passos
Relatório do T2 (.docx, como no T1): enunciado, SIL e escolha dos candidatos, modelo (equivalentes sem a linha + validação S. Simão–Jaguara), validação dos LCC (com a ressalva de z0 e sens_z0), regime (Ferranti), (e)/(f) com tabela por configuração e figura do pior caso, critérios (a)–(d), radar principal + barras, sensibilidades (CSV, fp = 1, ordem dos eixos, z0), conclusão. Premissas D1–D7 declaradas. Próxima parada: rascunho do relatório.

---

# VALIDAÇÃO — rodada 3 (12/12/2026, 20:05) — rascunho do relatório

Lido o .docx inteiro (pandoc). Conferi os números das Tabelas 1, 3, 6, 8, 9, 10 e 11 contra sil_cenarios.csv, equivalentes.csv, regime.csv, transitorios.csv, sens_z0.csv, criterios_regime.csv e areas.csv: **conferem**. Figura fig_onda_vencedor.png inspecionada.

## (a) Seção 5.2 — frase sobre a oscilação: correta na essência, precisa de 3 ajustes
A figura confirma: depois do fechamento, as tensões continuam com picos de 1,5–2 pu até o fim da janela (120 ms), sem decaimento visível. Os ajustes:
1. **Quantificar a "baixa frequência".** É o modo da indutância do equivalente de Itajubá com a capacitância da linha. Ordem de grandeza: L₁ = 442 mH; C ≈ b₁ℓ/ω = 7,61 µS/km × 140 km / 377 ≈ 2,8 µF; f ≈ 1/(2π√(LC)) ≈ 140 Hz. É baixa em relação à onda viajante (1/(4τ) ≈ 500 Hz para 140 km), mas é **maior que 60 Hz**. O texto deve dar o número. Medir pela FFT do .pl4 do pior caso (janela pós-fechamento) e citar o valor medido, não a estimativa. O amortecimento tem constante τ ≈ 2L₁/R₁ = 2·0,442/10,9 ≈ 80 ms, coerente com "pouco amortecida". Citar também.
2. **Trocar "a falta na fase A desloca o neutro"** (o sistema é solidamente aterrado atrás dos equivalentes) por: "com a falta fase-terra, as fases sãs sobem pelo fator de falta à terra, alto porque X₀/X₁ do equivalente de Itajubá ≈ 3,8". Estimativa (K = X₀/X₁ total ≈ 4): k = √3·√(K²+K+1)/(K+2) ≈ 1,33; somado ao Ferranti do lado aberto (≈ 1,24), o regime das fases sãs fica em ≈ 1,6 pu. **Medir no .pl4** a amplitude de 60 Hz das fases sãs no fim da simulação (ajuste por mínimos quadrados, como no T1) e citar esse valor como a sobretensão temporária sustentada. Esse número sustenta a frase "sobretensão temporária".
3. "Mantém picos perto de 2 pu por **dezenas** de milissegundos": a figura mostra cerca de 2 pu até 120 ms. Escrever "por mais de 100 ms" ou "durante toda a janela simulada".

## (b) Ampacidade da linha atual: aceita
3/4 × 3 190 A = 2 392,5 A. Equivale a 3 subcondutores × 797,5 A por subcondutor do 4×Rail. Como a linha atual está fora da normalização, serve como referência. Reescrever a nota da Tabela 10 assim: "estimada como 3 × a capacidade por subcondutor do 4×Rail do Desafio2 (3 190/4 = 797,5 A); só referência".

## (c) Conclusões (Seção 8): corretas, com 3 correções
1. **"Energizar por Itajubá é sempre o caso mais severo nas alternativas"** só vale com os equivalentes principais. Com os equivalentes do CSV, o pior lado em (e) da CST4 e da CSH2 é **Poços** (transitorios.csv). Qualificar no bullet 3 e também na Seção 5.1 ("Nas alternativas, o pior lado é sempre Itajubá…").
2. **Bullet 1:** escrever "P máxima teórica da linha (V²/x₁ℓ) de 8 169 MW". O número isolado parece absurdo para quem lê.
3. **Acrescentar o custo da escolha em relação à linha atual**, que hoje não aparece nas conclusões: a CSH6 6×Bluejay eleva (e) de 2,10 para 2,41 pu e (f) de 3,07 para 3,34 pu. Em troca, dobra a ampacidade (de ≈ 2 390 para 4 000 A), reduz as perdas pela metade (de 11,0 para 5,7 MW) e reduz o ΔV de 8,5 para 5,3 %.

## Outros ajustes
- Seção 6: "invertem-se só 1 par(es)" é resto de template. Escrever "inverte-se só um par".
- Seção 7, fórmula da área: reescrever como "A = ½ sen(2π/N) Σ sᵢsᵢ₊₁; o máximo (todas as notas = 1) é (N/2) sen(2π/N); a área é dada em % desse máximo".
- Conclusão, ampacidade de 4 000 A: dizer que é o teto da tabela EPE para 6 subcondutores (vários cabos saturam nele).
- Capa: faltam os nomes do grupo (o Matheus informa).

Depois desses ajustes o relatório está aprovado pelo revisor. Gerar também o PDF e montar a pasta de envio como no T1 (ENVIO_Trabalho2/: .docx, .pdf, LEIA-ME.txt e anexo com .atp e CSVs).
