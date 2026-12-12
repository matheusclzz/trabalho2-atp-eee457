"""SIL (Pn = V^2/Zc, Zc = sqrt(x1/b1), rotina sil_ckt.py do professor) da LT 102-1503 atual
e de todas as configuracoes LPNE de 500 kV do data/Desafio2. Saida: ../sil_cenarios.csv"""
import glob, os, numpy as np, pandas as pd
GH = r"C:/ATP/work/T2/gh/EEE457/data/Desafio2"
OUT = os.path.join(os.path.dirname(__file__), "..", "sil_cenarios.csv")
V, L = 500.0, 140.0
rows = []
# linha atual: stb-65.pdf, tabela "Parameters per kilometre", 102-1503 (F2, 3xRail)
r1, x1, b1 = 0.01964, 0.34107, 4.62429
zc = np.sqrt(x1 / (b1 * 1e-6))
rows.append(dict(config="STB65 atual (F2/A52)", cabo="3 x Rail", r1=r1, x1=x1, b1=b1,
                 Zc=zc, Pn_MW=V**2 / zc, Inormal_A=np.nan))
for f in sorted(glob.glob(os.path.join(GH, "Table_4-*_500*.csv"))):
    cfg = os.path.basename(f).split("_")[2].replace(".csv", "")
    d = pd.read_csv(f, index_col=0)
    for _, r in d.iterrows():
        zc = np.sqrt(r["x1 [Ω/km]"] / (r["b1 [μS/km]"] * 1e-6))
        rows.append(dict(config=cfg, cabo=r["Feixe/Cabo"], r1=r["r1 [Ω/km]"], x1=r["x1 [Ω/km]"],
                         b1=r["b1 [μS/km]"], Zc=zc, Pn_MW=V**2 / zc, Inormal_A=r["Normal [A]"]))
df = pd.DataFrame(rows)
df["Pn/Pn_atual"] = df["Pn_MW"] / df["Pn_MW"].iloc[0]
df.round(4).to_csv(OUT, index=False)
print(df.round(3).to_string())
