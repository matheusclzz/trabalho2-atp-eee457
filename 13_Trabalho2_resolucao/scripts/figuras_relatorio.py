"""Figuras do relatorio do T2 (../figuras/):
  fig_transitorios.png  : (e) e (f) por cenario, equivalentes sem a linha (cheio) e do CSV (vazio)
  fig_onda_vencedor.png : formas de onda do pior fechamento de (e) e (f) da 500CSH6 6xBluejay, energizacao pelo
                          lado mais severo (Itajuba), terminal aberto e barra da fonte
  fig_varredura_vencedor.png : pico no terminal aberto x instante de fechamento (e, f), dois lados
"""
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import pl4  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FIG = RAIZ / "figuras"
FIG.mkdir(exist_ok=True)
RUNS = Path(r"C:/ATP/work/T2/runs")
VB = 408248.29
plt.rcParams.update({"font.family": "serif", "font.size": 9, "figure.dpi": 150})
CORES = {"STB65 atual": "black", "CST4": "#D85A30", "CSH2": "#1D9E75", "CSH6": "#3266AD", "CSH7": "#534AB7"}
VENC = "CSH6_Bluejay"


def fig_transitorios():
    t = pd.read_csv(RAIZ / "transitorios.csv")
    ordem = (["atual"] + sorted(t[t.config == "CST4"].cenario.unique()) + sorted(t[t.config == "CSH2"].cenario.unique())
             + sorted(t[t.config == "CSH6"].cenario.unique()) + sorted(t[t.config == "CSH7"].cenario.unique()))
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.6), sharey=True)
    for ax, col, tit in zip(axs, ("e_pu", "f_pu"), ("(e) Energização: terminal aberto",
                                                    "(f) Energização com fase A em curto: fases sãs")):
        for i, c in enumerate(ordem):
            for eq, mk in (("sem_linha_PRINCIPAL", "o"), ("com_linha_CSV", "o")):
                r = t[(t.cenario == c) & (t["eq"] == eq)].iloc[0]
                cor = CORES[r.config]
                ax.plot(r[col], i, mk, color=cor, ms=6, mfc=cor if eq == "sem_linha_PRINCIPAL" else "white")
        ax.set_title(tit, fontsize=9.5)
        ax.set_xlabel("pico máximo no pior instante e pior lado (pu)")
        ax.grid(alpha=0.3)
    axs[0].set_yticks(range(len(ordem)))
    axs[0].set_yticklabels([o.replace("_", " ").replace("atual", "atual 3×Rail") for o in ordem], fontsize=7.5)
    axs[0].invert_yaxis()
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", color="gray", label="equivalentes sem a linha (principal)"),
         Line2D([], [], marker="o", ls="", color="gray", mfc="white", label="equivalentes do CSV (sensibilidade)")]
    axs[1].legend(handles=h, loc="lower right", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(FIG / "fig_transitorios.png", dpi=170)
    plt.close(fig)


def _pior(item):
    r = pd.read_csv(RAIZ / "cenarios" / VENC / "resumo.csv")
    r = r[(r["item"] == item) & (r.no == "aberto")].sort_values("pico_max_pu").iloc[-1]
    return int(r.k), r.tclose_ms / 1e3, r.caso


def fig_onda():
    fig, axs = plt.subplots(2, 2, figsize=(11, 6), sharex=True)
    for j, item in enumerate(("e", "f")):
        k, tc, caso = _pior(item)
        t, s, _ = pl4.ler_pl4(RUNS / VENC / f"{item}_{k:02d}" / f"{item}_{k:02d}.pl4")
        nos = {"A": ("APOCS", "AIABR", "Poços", "Itajubá"), "B": ("BITAJ", "BPABR", "Itajubá", "Poços")}[caso]
        for i, (no, nome) in enumerate(((nos[0], f"barra da fonte ({nos[2]})"), (nos[1], f"terminal aberto ({nos[3]})"))):
            ax = axs[i, j]
            for f, c in zip("ABC", ("tab:red", "tab:green", "tab:blue")):
                ax.plot(t * 1e3, s[f"v:{no}{f}"] / VB, c, lw=0.8, label=f"fase {f}")
            ax.axvline(tc * 1e3, ls="--", c="k", lw=0.6)
            ax.set_title(f"({item}) energiza por {nos[2]}, fechamento em {tc * 1e3:.2f} ms: {nome}", fontsize=8.5)
            ax.set_ylabel("V (pu)")
            ax.grid(alpha=0.3)
            ax.set_xlim(0, 120)
    axs[0, 0].legend(fontsize=7, loc="lower left")
    for ax in axs[1]:
        ax.set_xlabel("t (ms)")
    fig.tight_layout()
    fig.savefig(FIG / "fig_onda_vencedor.png", dpi=170)
    plt.close(fig)


def fig_varredura():
    v = pd.read_csv(RAIZ / "cenarios" / VENC / "varredura.csv")
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
    for ax, item in zip(axs, ("e", "f")):
        d = v[(v["item"] == item) & (v.no == "aberto")]
        if item == "f":
            d = d[d.fase != "A"]
        for (caso, lado), g in d.groupby(["caso", "lado"]):
            m = g.groupby("tclose_ms").pico_pu.max()
            ax.plot(m.index, m.values, "o-", ms=3, lw=1, label=f"energiza por {lado.replace('Pocos', 'Poços').replace('Itajuba', 'Itajubá')}")
        ax.set_title(f"({item}) terminal aberto, maior fase{' sã' if item == 'f' else ''}", fontsize=9.5)
        ax.set_xlabel("instante de fechamento (ms)")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=7.5)
    axs[0].set_ylabel("pico (pu)")
    fig.tight_layout()
    fig.savefig(FIG / "fig_varredura_vencedor.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    fig_transitorios()
    fig_onda()
    fig_varredura()
    print(sorted(p.name for p in FIG.glob("*.png")))
