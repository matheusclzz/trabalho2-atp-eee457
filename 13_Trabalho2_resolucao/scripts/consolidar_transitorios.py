"""Junta os resumo.csv de cenarios/* em ../transitorios.csv (uma linha por cenario e equivalente).

Criterios (DECISOES.md, D3 e D6):
  e_pu = pico maximo fase-terra no terminal aberto, pior instante, pior lado (Pocos ou Itajuba)
  f_pu = pico maximo nas fases sas (B, C), terminal aberto ou barra da fonte, pior instante, pior lado
Colunas auxiliares por lado e no.
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
rows = []
for p in sorted((RAIZ / "cenarios").glob("*/resumo.csv")):
    d = pd.read_csv(p)
    r = dict(cenario=d.cenario.iloc[0], eq=d["eq"].iloc[0])
    for _, x in d.iterrows():
        r[f"{x['item']}_{x['lado']}_{x['no']}_pu"] = x.pico_max_pu
        r[f"{x['item']}_{x['lado']}_{x['no']}_medio_pu"] = x.pico_medio_pu
    e = d[(d.item == "e") & (d.no == "aberto")]
    f = d[d.item == "f"]
    r["e_pu"] = e.pico_max_pu.max()
    r["e_pior_lado"] = e.loc[e.pico_max_pu.idxmax(), "lado"]
    r["f_pu"] = f.pico_max_pu.max()
    r["f_pior_lado"] = f.loc[f.pico_max_pu.idxmax(), "lado"]
    r["f_pior_no"] = f.loc[f.pico_max_pu.idxmax(), "no"]
    rows.append(r)
df = pd.DataFrame(rows)
cfg = df.cenario.str.split("_").str[0]
df.insert(1, "config", cfg.where(cfg != "atual", "STB65 atual"))
df = df.sort_values(["eq", "config", "cenario"])
df.round(4).to_csv(RAIZ / "transitorios.csv", index=False)
cols = ["cenario", "e_pu", "e_pior_lado", "f_pu", "f_pior_lado", "f_pior_no"]
for eq, g in df.groupby("eq"):
    print(f"== {eq}")
    print(g[cols].round(3).to_string(index=False))
