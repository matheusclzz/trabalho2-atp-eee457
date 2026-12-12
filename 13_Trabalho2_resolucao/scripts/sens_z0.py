"""Sensibilidade de z0 (VALIDACAO_T2.md, item b): para-raios 2 OPGW e 2 EHS nas 4 configuracoes com Rail.
Mesma calibracao de R (r1 do Desafio2); gera <cfg>_Rail_<modo>.lin e roda rodar_t2 (equivalentes principais).
Saida: ../sens_z0.csv (z0 do LCC e criterios e, f)."""
import subprocess, sys
import pandas as pd
import lpne_lcc as L
import seq_params

GH = L.GH
rows = []
for modo in ("T1", "2OPGW", "2EHS"):
    L.PR_MODO = modo
    for cfg in ("CST4", "CSH2", "CSH6", "CSH7"):
        t = pd.read_csv(GH / "data" / "Desafio2" / L.TABELAS[cfg], index_col=0)
        t = t[t["Feixe/Cabo"].str.contains("Rail")].iloc[0]
        n = int(t["Feixe/Cabo"].split("x")[0])
        r_sub = n * t["r1 [Ω/km]"]
        for _ in range(2):
            s = seq_params.seq(L.geometria(cfg, "Rail", r_sub), f"z0_{cfg}_{modo}")
            r_sub *= t["r1 [Ω/km]"] / s["r1"]
        conds = L.geometria(cfg, "Rail", r_sub)
        s = seq_params.seq(conds, f"z0_{cfg}_{modo}")
        cen = f"{cfg}_Rail" if modo == "T1" else f"{cfg}_Rail_{modo}"
        if modo != "T1":
            (L.WORK / f"{cen}.lin").write_text(L.linha_lin(cfg, "Rail", conds), encoding="latin1")
            subprocess.run([sys.executable, "rodar_t2.py", cen], check=True, stdout=subprocess.DEVNULL)
        res = pd.read_csv(L.RAIZ / "cenarios" / cen / "resumo.csv")
        e = res[(res["item"] == "e") & (res.no == "aberto")].pico_max_pu.max()
        f = res[res["item"] == "f"].pico_max_pu.max()
        rows.append(dict(para_raios=modo, config=cfg, cenario=cen, r0=s["r0"], x0=s["x0"], b0=s["b0"],
                         r0_desvio_pct=100 * (s["r0"] / t["r0 [Ω/km]"] - 1), x0_desvio_pct=100 * (s["x0"] / t["x0 [Ω/km]"] - 1),
                         e_pu=e, f_pu=f))
        print(rows[-1])
df = pd.DataFrame(rows)
df.round(4).to_csv(L.RAIZ / "sens_z0.csv", index=False)
print(df.pivot(index="config", columns="para_raios", values="f_pu").loc[["CST4", "CSH2", "CSH6", "CSH7"]].round(3))
print(df.pivot(index="config", columns="para_raios", values="e_pu").loc[["CST4", "CSH2", "CSH6", "CSH7"]].round(3))
