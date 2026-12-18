# CSH7 com 6 × Bluejay — material para atualizar o relatório

O circuito de 500 kV Poços de Caldas (102) – Itajubá (1503), de 140 km, foi implementado no ATPDraw 7.8p4 com a geometria 500CSH7 e os equivalentes de sequência positiva e zero das duas barras do arquivo `stb65_Zcc_60Hz_semcargas.csv` do professor. A linha usa quatro seções JMarti, de 23,33, 46,67, 46,67 e 23,33 km, com rotações ABC, BCA, CAB e ABC. O passo de integração é 2 µs e o tempo final é 200 ms. No item (f), a fase A no terminal remoto está em curto franco à terra antes da energização.

A 500CSH7 com 6 × Bluejay tem SIL de 1.699,0 MW. Na ordem dos critérios do enunciado e com os equivalentes publicados, a área do radar é 50,00%, contra 49,05% para a 500CSH6 com o mesmo cabo. Na sensibilidade com os equivalentes recalculados após a retirada da LT, a CSH6 chega a 50,33% e a CSH7, a 50,01%.

## Conferência dos casos no ATPDraw

| Item | Terminal energizado | Fechamento (ms) | Pico no terminal aberto (pu) | Fase do pico |
|---|---|---:|---:|---|
| (e) | Poços de Caldas | 25,6667 | 2,1818 | A |
| (e) | Itajubá | 28,1667 | 2,2491 | C |
| (f) | Poços de Caldas | 28,1667 | 2,9843 | C |
| (f) | Itajubá | 28,1667 | 3,0428 | C |

Os projetos `.acp` foram abertos e executados com F2 no ATPDraw. Os quatro picos foram medidos nos `.pl4` exportados e coincidem com as varreduras publicadas a quatro casas decimais. Os `.atp` exportados foram testados também pelo solver com os `.pch` na mesma pasta.

Use `fig_atpdraw_item_e.png` como figura do circuito de energização sem defeito e `fig_atpdraw_item_f.png` para a energização com uma fase em curto. As figuras são capturas da interface. `validacao_atpdraw_csh7.csv` é a fonte dos quatro valores acima.

- [Equivalentes do professor](https://github.com/acslima/EEE457/blob/main/sistema_teste/STB65_equivalentes/stb65_Zcc_60Hz_semcargas.csv)
- [Tabela 500CSH7](https://github.com/acslima/EEE457/blob/main/data/Desafio2/Table_4-21_500CSH7.csv)
- [Áreas e análise de sensibilidade publicadas](https://github.com/matheusclzz/trabalho2-atp-eee457/blob/main/ENVIO_Trabalho2/Anexo_simulacoes_ATP/robustez_radar.csv)
