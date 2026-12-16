"""Monta ENVIO_Trabalho2/ no mesmo formato do ENVIO_Trabalho1: relatorio (.docx; o .pdf e gerado pelo Word a parte),
LEIA-ME.txt e Anexo_simulacoes_ATP/ com os .atp do pior caso de cada cenario e os CSV de resultados."""
import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ENVIO = RAIZ.parent / "ENVIO_Trabalho2"
NOME = "Trabalho2_Desempenho_LT500_Pocos_Itajuba"
CSVS = ["sil_cenarios.csv", "equivalentes.csv", "validacao_lcc.csv", "regime.csv", "transitorios.csv", "sens_z0.csv",
        "criterios_regime.csv", "areas.csv", "oscilacao_vencedor.csv", "carga_atp.csv", "robustez_bergeron.csv", "robustez_ehs.csv",
        "robustez_fino.csv", "robustez_falta.csv", "robustez_dt.csv", "robustez_radar.csv", "auditoria_constantes.csv",
        "auditoria_regime_f.csv",
        "validacao_montador_ssj.csv", "validacao_atpdraw.csv"]

anexo = ENVIO / "Anexo_simulacoes_ATP"
if anexo.exists():
    shutil.rmtree(anexo)
anexo.mkdir(parents=True)
shutil.copy(RAIZ / f"{NOME}.docx", ENVIO / f"{NOME}.docx")
for c in CSVS:
    shutil.copy(RAIZ / c, anexo / c)
shutil.copytree(RAIZ / "atpdraw", anexo / "atpdraw")
n = 0
for d in sorted((RAIZ / "cenarios").iterdir()):
    dst = anexo / "cenarios" / d.name
    dst.mkdir(parents=True)
    for f in ("pior_e.atp", "pior_f.atp", "varredura.csv", "resumo.csv", "regime.atp"):
        if (d / f).exists():
            shutil.copy(d / f, dst / f)
            n += 1

LEIA = f"""Trabalho 2 - Desempenho em regime e transitorio de um circuito de 500 kV
LT Pocos de Caldas (102) - Itajuba (1503), 140 km, STB-65
EEE457 - Transmissao de Energia Eletrica - 2026/2 - Prof. Antonio Carlos Siqueira de Lima

Conteudo
- {NOME}.pdf / .docx : relatorio.
- Anexo_simulacoes_ATP/ : arquivos de entrada do ATP (.atp) e tabelas de resultados.
    sil_cenarios.csv       : SIL da linha atual e das configuracoes de 500 kV da EPE (Desafio2)
    equivalentes.csv       : equivalentes de Thevenin (seq. + e 0) de Pocos e Itajuba, sem a linha (principal)
                             e do CSV do GitHub (sensibilidade); validacao com S. Simao-Jaguara
    validacao_lcc.csv      : parametros por km dos LCC (ATP) x tabelas do Desafio2
    regime.csv             : efeito Ferranti com os equivalentes, ATP x quadripolo exato
    transitorios.csv       : criterios (e) e (f) por cenario e equivalente
    sens_z0.csv            : sensibilidade de (e) e (f) aos para-raios (sequencia zero)
    criterios_regime.csv   : criterios (a)-(d) e SIL
    areas.csv              : notas normalizadas e areas do radar (todas as variantes)
    oscilacao_vencedor.csv : frequencia, amortecimento e sobretensao temporaria do cenario vencedor
    carga_atp.csv          : criterios (b) e (c) simulados no ATP com a linha carregada (JMarti e Bergeron)
    robustez_*.csv         : (e) e (f) com a linha em Bergeron, com o cabo de aco seccionado (ehs), com fechamento de
                             0,1 em 0,1 ms (fino), com a falta em outras fases e pontos (falta) e com dt = 1 us (dt);
                             robustez_radar.csv resume o efeito de cada variante na escolha
    auditoria_*.csv        : conferencias independentes do ATP (constantes de linha e regime com falta)
    validacao_montador_ssj.csv : montador por script x ATPDraw do professor (exemplo S. Simao-Jaguara)
    validacao_atpdraw.csv  : caso vencedor rodado no ATPDraw x script
    atpdraw/               : projetos ATPDraw 7.8 do caso vencedor (500CSH6 6xBluejay), cada um com a energizacao
                             por Pocos e por Itajuba:
        T2_CSH6_Bluejay_item_e.acp : energizacao sem defeito
        T2_CSH6_Bluejay_item_f.acp : energizacao com a fase A em curto no terminal aberto
        (.atp autocontido e .lis de cada um; CSH6_Bluejay.alc = dados do LCC)
    cenarios/<cenario>/    : um por cenario (atual = linha 3xRail do STB-65; <config>_<cabo> = alternativas;
                             sufixo _csv = equivalentes do CSV do GitHub; _2OPGW/_2EHS = sensibilidade de para-raios)
        pior_e.atp  : energizacao no pior instante de fechamento (item e)
        pior_f.atp  : energizacao com a fase A em curto no terminal aberto, pior instante (item f)
        varredura.csv / resumo.csv : picos por no e fase nos 34 instantes de fechamento (16,67 a 33,17 ms)
  Cada .atp tem os dois casos do exemplo do professor: A = energiza por Pocos (Itajuba aberto),
  B = energiza por Itajuba (Pocos aberto). 1 pu = 408 248 V de pico fase-terra.

Como rodar
- Solver: tpgigm.exe (atpmingw 2024); tambem roda no tpbigm (circuito pequeno).
- Pela linha de comando: definir GNUDIR=<pasta do solver>\\ e rodar  tpgigm.exe both <arquivo>.atp s -R
- Os .atp sao autocontidos (blocos JMarti incluidos, sem $INSERT).
"""
(ENVIO / "LEIA-ME.txt").write_bytes(LEIA.replace("\n", "\r\n").encode("ascii"))
print(ENVIO, n, "arquivos de cenario")
