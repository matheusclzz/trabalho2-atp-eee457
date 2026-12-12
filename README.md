# Trabalho 2 de ATP — EEE457 Transmissão de Energia Elétrica (UFRJ, 2026/2)

**Análise de desempenho em regime e transitório de um circuito de 500 kV.** O circuito é a LT Poços de Caldas (102) – Itajubá (1503), de 140 km, do sistema-teste STB-65. O trabalho escolhe um circuito de potência natural elevada por análise multicritério (radar), com simulações no ATP. Prof. Antonio Carlos Siqueira de Lima.

**Resultado:** 500CSH6 com 6×Bluejay (SIL de 1 475 MW, contra 920,5 MW da linha atual).

## Por onde começar

1. **`HANDOFF_T2.md`**: guia para quem não tem nenhum contexto. Explica o que foi feito, a ordem de leitura, o mapa dos arquivos, como reproduzir tudo e o que um revisor pode questionar.
2. **`ENVIO_Trabalho2/Trabalho2_Desempenho_LT500_Pocos_Itajuba.pdf`**: o relatório final.
3. **`13_Trabalho2_resolucao/`**: `DECISOES.md` (premissas), `RESULTADOS.md` (diário), `VALIDACAO_T2.md` e `RESPOSTA_CLAUDE_CODE.md` (revisão), além de CSVs, cenários simulados, scripts e figuras.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `01`, `02` | instalação do ATP (solver atpmingw 2024, ATPDraw 7.8, manual, script do professor) |
| `05` | sistema-teste STB-65 (unifilar e parâmetros por km) |
| `08` | cópia do GitHub da disciplina (acslima/EEE457): tabelas `Desafio2`, matriz nodal do STB-65, script do radar |
| `09` | enunciado do T2 e exemplo de radar |
| `10` | exemplo do professor: energização da LT São Simão–Jaguara (gabarito do modelo) |
| `12` | aulas de compensação de LT de 500 kV e notebook do professor |
| `13_Trabalho2_resolucao/` | resolução completa |
| `ATP_work_essencial/` | arquivos do ATP que os scripts leem em `C:\ATP\work` (sem os `.pl4`) |
| `ENVIO_Trabalho2/` | o que foi entregue: relatório `.docx`/`.pdf` e anexo com `.atp` e CSVs |
| `CLAUDE_T2.md` | instruções originais dadas ao agente executor |

## Como o trabalho foi feito

- O **Claude Code** rodou o ATP pela linha de comando e escreveu os scripts e o relatório.
- Um **chat do claude.ai** revisou em três rodadas, recalculando a partir dos CSVs, e decidiu as questões de método.
- **Regra:** todo número do relatório vem de um CSV gerado por script.
- Os `.pl4` e as varreduras intermediárias (≈ 3,7 GB) não estão no repositório; os scripts regeneram tudo.

## Relação com o Trabalho 1

Alguns arquivos citam o Trabalho 1 da mesma disciplina (pasta `11_Trabalho1_resolucao`, `HANDOFF.md`, "convenção do T1"). Ele está em https://github.com/matheusclzz/trabalho-atp-eee457. Para revisar o T2 não é preciso abri-lo: o que o T2 usa do T1 está copiado aqui (`ATP_work_essencial/T1/ana/stb65_3.atp` e os scripts em `13_Trabalho2_resolucao/scripts/`).
