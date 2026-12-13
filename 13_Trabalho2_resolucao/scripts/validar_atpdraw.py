"""Compara o caso montado e rodado no ATPDraw (atpdraw/T2_CSH6_Bluejay.acp; .pl4 gerado pelo ATPDraw com F2)
com o montador por script, cenario CSH6_Bluejay, equivalentes principais, item (e), fechamento em 16,667 ms.

Duas referencias do script:
  script_pu            : o caso do lote (rodar_t2, varredura k = 0); a LT e energizada pela ponta do trecho a nos
                         dois casos (orientacao do STB-65 a partir de Pocos);
  script_mesma_orient  : o script com a mesma orientacao de transposicao do arquivo do professor usado no ATPDraw
                         (no caso A a fonte fica na ponta do trecho d). Isola o efeito da orientacao.
Saida: ../validacao_atpdraw.csv
"""
import numpy as np
import pandas as pd

import atp_run
import montar_t2 as m
import pl4
from rodar_t2 import WORK, linha_do_cenario

VB = 408248.29
CEN = "CSH6_Bluejay"


def picos(path, nos):
    t, s, _ = pl4.ler_pl4(path)
    k = t >= 1 / 60 - 1e-9
    return {(no, f): np.abs(s[f"v:{no}{f}"][k]).max() / VB for no in nos for f in "ABC"}


def main():
    ad = picos(r"C:/ATP/ATPDraw/ATP/T2_CSH6_Bluejay.pl4", ["POCOS", "ITABR", "ITAJU", "POABR"])
    v = pd.read_csv(m.RAIZ / "cenarios" / CEN / "varredura.csv")
    v = v[(v["item"] == "e") & (v.k == 0)]
    # script com a orientacao do ATPDraw no caso A: o caso B do montador energiza pela ponta d; troca-se o equivalente
    eq = m.equivalentes()
    eq_orig = m.equivalentes
    m.equivalentes = lambda caso=None: {102: eq[1503], 1503: eq[102]}
    p = m.montar(WORK / "valid_orient" / "o.atp", linha_do_cenario(CEN), 1 / 60, 1 / 60, tmax=0.06)
    m.equivalentes = eq_orig
    orient = picos(atp_run.rodar(p), ["BITAJ", "BPABR"])
    mapa = {("A", "fonte"): ("POCOS", "BITAJ"), ("A", "aberto"): ("ITABR", "BPABR"),
            ("B", "fonte"): ("ITAJU", None), ("B", "aberto"): ("POABR", None)}
    rows = []
    for (caso, no), (nd, no_or) in mapa.items():
        for f in "ABC":
            a = ad[(nd, f)]
            sc = v[(v.caso == caso) & (v.no == no) & (v.fase == f)].pico_pu.iloc[0]
            so = orient[(no_or, f)] if no_or else sc          # no caso B a orientacao ja e a mesma
            rows.append(dict(energiza_por={"A": "Pocos", "B": "Itajuba"}[caso], no=no, fase=f, atpdraw_pu=a,
                             script_pu=sc, script_mesma_orient_pu=so, dif_pu=a - sc, dif_mesma_orient_pu=a - so))
    df = pd.DataFrame(rows).round(4)
    df.to_csv(m.RAIZ / "validacao_atpdraw.csv", index=False)
    print(df.to_string(index=False))
    print("max |dif| = %.3f pu; com a mesma orientacao = %.3f pu" % (df.dif_pu.abs().max(), df.dif_mesma_orient_pu.abs().max()))


if __name__ == "__main__":
    main()
