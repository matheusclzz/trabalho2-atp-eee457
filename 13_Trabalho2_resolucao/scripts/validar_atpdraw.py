"""ATPDraw x script no caso vencedor (500CSH6 6xBluejay, equivalentes principais), itens (e) e (f).

Projetos montados e rodados (F2) na interface do ATPDraw 7.8:
  atpdraw/T2_CSH6_Bluejay_item_e.acp : fecha em 17,1667 ms (caso A, Pocos) e 22,6667 ms (caso B, Itajuba)
  atpdraw/T2_CSH6_Bluejay_item_f.acp : 28,1667 ms (A) e 19,6667 ms (B), fase A em curto franco no terminal aberto
Sao os piores instantes de cada lado em cenarios/CSH6_Bluejay/resumo.csv. A LT tem a mesma orientacao nos dois
(trecho a do lado de Pocos). A diferenca que resta e o ajuste JMarti: o ATPDraw usa rotina propria ("Internal
calculation"), o script usa o JMARTI SETUP do ATP.
Le os .pl4 em C:/ATP/ATPDraw/ATP (gerados pelo F2). Saida: ../validacao_atpdraw.csv
"""
import numpy as np
import pandas as pd

import montar_t2 as m
import pl4

VB = 408248.29
NOS = {("A", "fonte"): "POCOS", ("A", "aberto"): "ITABR", ("B", "fonte"): "ITAJU", ("B", "aberto"): "POABR"}


def main():
    v = pd.read_csv(m.RAIZ / "cenarios" / "CSH6_Bluejay" / "varredura.csv")
    r = pd.read_csv(m.RAIZ / "cenarios" / "CSH6_Bluejay" / "resumo.csv")
    rows = []
    for item in "ef":
        t, s, _ = pl4.ler_pl4(f"C:/ATP/ATPDraw/ATP/T2_CSH6_Bluejay_item_{item}.pl4")
        for (caso, no), nd in NOS.items():
            w = r[(r["item"] == item) & (r.caso == caso) & (r.no == "aberto")].iloc[0]
            k = t >= round(w.tclose_ms / 1e3, 7) - 1e-9
            for f in "ABC":
                if item == "f" and f == "A":
                    continue
                a = np.abs(s[f"v:{nd}{f}"][k]).max() / VB
                sc = v[(v["item"] == item) & (v.k == w.k) & (v.caso == caso) & (v.no == no) & (v.fase == f)].pico_pu.iloc[0]
                rows.append(dict(item=item, energiza_por={"A": "Pocos", "B": "Itajuba"}[caso], tclose_ms=w.tclose_ms,
                                 no=no, fase=f, atpdraw_pu=a, script_pu=sc, dif_pu=a - sc))
    df = pd.DataFrame(rows).round(4)
    df.to_csv(m.RAIZ / "validacao_atpdraw.csv", index=False)
    print(df.to_string(index=False))
    print("max |dif| = %.3f pu" % df.dif_pu.abs().max())


if __name__ == "__main__":
    main()
