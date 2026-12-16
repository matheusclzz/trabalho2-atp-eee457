"""Radar (polígono de 6 vértices) + barras de área, no estilo de lt138kv_polygon7.py do professor.

Vértices (enunciado): (a) ampacidade [maior melhor], (b) perfil de tensão dV% [menor melhor, invertido],
(c) perdas [menor, inv.], (d) P máxima V²/(X l) [maior], (e) sobretensão de energização [menor, inv.],
(f) energização com fase em curto [menor, inv.].
Normalização min-max sobre os 19 candidatos LPNE (DECISOES.md, revisão D1). A linha atual não entra no min-max:
aparece como contorno tracejado de referência, cortada em [0, 1].
Área: A = ½ Σ r_i r_{i+1} sin(2π/N); A_max = (N/2) sin(2π/N); resultado em % de A_max.

Saídas (../): areas.csv; radar_principal.png (equivalentes sem a linha, fp = 0,92);
radar_sensibilidade_csv.png (e, f com os equivalentes do CSV); radar_csh6.png (só CSH6, normalização do conjunto amplo).
"""
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
plt.rcParams.update({"font.family": "serif", "font.size": 9, "legend.fontsize": 7.5, "figure.dpi": 150})

CRIT = [("a", "a_ampacidade_A", False, "(a) Ampacidade"),
        ("b", "b_dV_pct", True, "(b) Perfil de\ntensão"),
        ("c", "c_perdas_MW", True, "(c) Perdas"),
        ("d", "d_Pmax_MW", False, "(d) P máxima"),
        ("e", "e_pu", True, "(e) Sobretensão\nenergização"),
        ("f", "f_pu", True, "(f) Energização\ncom fase em curto")]
N = len(CRIT)
A_MAX = N / 2 * np.sin(2 * np.pi / N)
CORES = {"CST4": plt.cm.Oranges, "CSH2": plt.cm.Greens, "CSH6": plt.cm.Blues, "CSH7": plt.cm.Purples}


def area(sv):
    return 0.5 * sum(sv[i] * sv[(i + 1) % N] * np.sin(2 * np.pi / N) for i in range(N))


def tabela(eq, b_col="b_dV_pct", c_col="c_perdas_MW"):
    cr = pd.read_csv(RAIZ / "criterios_regime.csv")
    tr = pd.read_csv(RAIZ / "transitorios.csv")
    tr = tr[(tr["eq"] == eq) & tr.cenario.isin(cr.cenario)][["cenario", "e_pu", "f_pu"]]
    d = cr.merge(tr, on="cenario")
    d["b_crit"], d["c_crit"] = d[b_col], d[c_col]
    return d


def area_media_ordens(sv):
    """Media da area sobre as 60 ordenacoes ciclicas distintas dos 6 vertices (robustez a ordem dos eixos).
    Forma fechada (cada par e vizinho com a mesma probabilidade): media = sum_{i<j} s_i s_j / 15 = [(sum s)^2 - sum s^2]/30
    (em % de A_max). Conferida abaixo contra a enumeracao."""
    import itertools
    ordens = [(0,) + p for p in itertools.permutations(range(1, N)) if p[0] < p[-1]]   # sem rotacao nem reflexo
    m = float(np.mean([area([sv[i] for i in o]) / A_MAX * 100 for o in ordens]))
    fechada = (sum(sv) ** 2 - sum(x * x for x in sv)) / 30 * 100
    assert abs(m - fechada) < 1e-9, (m, fechada)
    return m


def pontuar(d):
    cand = d[d.candidato]
    cols = {"a": "a_ampacidade_A", "b": "b_crit", "c": "c_crit", "d": "d_Pmax_MW", "e": "e_pu", "f": "f_pu"}
    for k, _, inv, _ in CRIT:
        col = cols[k]
        lo, hi = cand[col].min(), cand[col].max()
        s = (d[col] - lo) / (hi - lo) if hi > lo else 0.5
        d[f"s_{k}"] = np.clip(1 - s if inv else s, 0, 1)
    d["area_pct"] = [area([r[f"s_{k}"] for k, *_ in CRIT]) / A_MAX * 100 for _, r in d.iterrows()]
    d["area_media_ordens_pct"] = [area_media_ordens([r[f"s_{k}"] for k, *_ in CRIT]) for _, r in d.iterrows()]
    d.loc[~d.candidato, ["area_pct", "area_media_ordens_pct"]] = np.nan          # referência não concorre
    return d


def cor(d):
    out = {}
    for cfg, cmap in CORES.items():
        g = d[d.config == cfg].sort_values("SIL_MW")
        for i, c in enumerate(g.cenario):
            out[c] = cmap(0.45 + 0.5 * i / max(len(g) - 1, 1))
    out["atual"] = "black"
    return out


def figura(d, png, titulo, so=None):
    cores = cor(d)
    ang = np.linspace(0, 2 * np.pi, N, endpoint=False)
    angc = np.append(ang, ang[0])
    fig = plt.figure(figsize=(13, 6.2))
    ax = fig.add_subplot(1, 2, 1, projection="polar")
    ax.set_thetagrids(np.degrees(ang), [c[3] for c in CRIT], fontsize=8)
    ax.xaxis.set_tick_params(pad=6)
    for lab, al in zip(ax.get_xticklabels(), ang):      # rotulos para fora do circulo
        lab.set_horizontalalignment("left" if np.cos(al) > 0.1 else "right" if np.cos(al) < -0.1 else "center")
    ax.set_ylim(0, 1)
    ax.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["25%", "50%", "75%", "100%"], fontsize=6, color="gray")
    ax.grid(color="gray", alpha=0.25, lw=0.5)
    cand = d[d.candidato] if so is None else d[d.candidato & (d.config == so)]
    opt = cand.loc[cand.area_pct.idxmax()]
    for _, r in cand.iterrows():
        sv = [r[f"s_{k}"] for k, *_ in CRIT]
        isopt = r.cenario == opt.cenario
        ax.plot(angc, sv + sv[:1], color=cores[r.cenario], lw=2.5 if isopt else 0.8, alpha=0.95 if isopt else 0.45,
                label=f"{r.cenario} ({r.area_pct:.1f}%)" if isopt else "_nolegend_")
        ax.fill(ang, sv, color=cores[r.cenario], alpha=0.22 if isopt else 0.03)
    ref = d[~d.candidato].iloc[0]
    sv = [ref[f"s_{k}"] for k, *_ in CRIT]
    ax.plot(angc, sv + sv[:1], "k--", lw=1.2, label="linha atual 3×Rail (referência, fora da normalização)")
    from matplotlib.patches import Patch
    hs, ls = ax.get_legend_handles_labels()
    cfgs = [c for c in CORES if (so is None or c == so)]
    hs += [Patch(color=CORES[c](0.75)) for c in cfgs]
    ls += [f"500{c}" for c in cfgs]
    ax.legend(hs, ls, loc="lower left", bbox_to_anchor=(-0.22, -0.24), fontsize=7, ncol=2)
    ax.set_title(f"Ótimo multicritério: {opt.cenario}  ({opt.area_pct:.1f}% do máximo)", fontsize=9.5, pad=16)

    bx = fig.add_subplot(1, 2, 2)
    srt = cand.sort_values("area_pct")
    bx.barh(srt.cenario, srt.area_pct, color=[cores[c] for c in srt.cenario], height=0.65)
    for i, (c, v) in enumerate(zip(srt.cenario, srt.area_pct)):
        bx.text(v + 0.5, i, f"{v:.1f}%", va="center", fontsize=7)
    bx.axvline(opt.area_pct, color="#1D9E75", ls="--", lw=1)
    bx.set_xlabel("Área do polígono (% do máximo teórico)")
    bx.set_xlim(0, max(100, srt.area_pct.max() * 1.12))
    bx.grid(axis="x", alpha=0.3)
    bx.tick_params(axis="y", labelsize=7.5)
    bx.set_title("Área por cenário", fontsize=9.5)
    fig.suptitle(titulo, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(RAIZ / png, dpi=150)
    plt.close(fig)
    return opt.cenario


def main():
    casos = {
        "principal": dict(eq="sem_linha_PRINCIPAL"),
        "csv": dict(eq="com_linha_CSV"),
        "fp1": dict(eq="sem_linha_PRINCIPAL", b_col="b_dV_pct_fp1", c_col="c_perdas_MW_fp1"),
    }
    res = {}
    for nome, kw in casos.items():
        res[nome] = pontuar(tabela(**kw))
    titulo = "LT 500 kV Poços de Caldas–Itajubá (140 km): 19 alternativas de potência natural elevada"
    v1 = figura(res["principal"], "radar_principal.png", titulo + "\nequivalentes sem a linha; carga 921 MW, fp 0,92")
    v2 = figura(res["csv"], "radar_sensibilidade_csv.png", titulo + "\nsensibilidade: (e), (f) com os equivalentes do CSV do GitHub")
    v3 = figura(res["principal"], "radar_csh6.png",
                "500CSH6 — 8 cabos, normalização do conjunto amplo (19 alternativas)\n"
                "(e) e (f) praticamente não variam entre os cabos de uma mesma torre", so="CSH6")
    base = res["principal"]
    out = base[["cenario", "config", "cabo", "candidato", "SIL_MW"] + [c[1] if c[0] in "ad" else c[1] for c in CRIT]
               + [f"s_{k}" for k, *_ in CRIT] + ["area_pct"]].copy()
    out = out.rename(columns={"area_pct": "area_pct_principal"})
    out["area_pct_csv"] = res["csv"].area_pct.values
    out["area_pct_fp1"] = res["fp1"].area_pct.values
    out["area_pct_media_ordens"] = base.area_media_ordens_pct.values
    out["area_pct_media_ordens_csv"] = res["csv"].area_media_ordens_pct.values
    for c in ("principal", "csv", "fp1", "media_ordens", "media_ordens_csv"):
        out[f"rank_{c}"] = out[f"area_pct_{c}"].rank(ascending=False)
    out.sort_values("area_pct_principal", ascending=False).round(4).to_csv(RAIZ / "areas.csv", index=False)
    print(out.sort_values("area_pct_principal", ascending=False)[
        ["cenario", "area_pct_principal", "area_pct_csv", "area_pct_fp1", "area_pct_media_ordens", "area_pct_media_ordens_csv"] + [f"s_{k}" for k, *_ in CRIT]].round(3).to_string(index=False))
    print("vencedor principal:", v1, "| sensibilidade CSV:", v2, "| CSH6:", v3)

    robustez(res)


def robustez(res):
    """Resume cada variante: quem vence na ordem de eixos do enunciado, quem vence na area media das 60 ordens e
    quantas das 60 ordens cada finalista vence. Saida: ../robustez_radar.csv"""
    import itertools
    ordens = [(0,) + p for p in itertools.permutations(range(1, N)) if p[0] < p[-1]]
    var = {"Principal (JMarti, 0,5 ms, fp 0,92)": res["principal"], "fp = 1": res["fp1"],
           "Equivalentes do CSV do GitHub": res["csv"]}
    for nome, arq in (("Fechamento de 0,1 em 0,1 ms", "fino"), ("Cabo de aço EAR seccionado", "ehs"),
                      ("LT em Bergeron", "bergeron")):
        q = pd.read_csv(RAIZ / f"robustez_{arq}.csv").set_index("cenario")
        d = tabela("sem_linha_PRINCIPAL")
        d = d[d.candidato].copy()
        d["e_pu"], d["f_pu"] = d.cenario.map(q.e_pu), d.cenario.map(q.f_pu)
        assert d[["e_pu", "f_pu"]].notna().all().all() and len(d) == 19
        var[nome] = pontuar(d)
    rows = []
    for nome, d in var.items():
        c = d[d.candidato].set_index("cenario")
        S = {k: [r[f"s_{q}"] for q, *_ in CRIT] for k, r in c.iterrows()}
        v = {}
        for o in ordens:
            b = max(S, key=lambda k: area([S[k][i] for i in o]))
            v[b] = v.get(b, 0) + 1
        seg = c.area_media_ordens_pct.drop(c.area_media_ordens_pct.idxmax())
        rows.append(dict(variante=nome.replace(",", "."), vence_enunciado=c.area_pct.idxmax(),
                         area_CSH6_Bluejay=c.area_pct["CSH6_Bluejay"], area_CSH7_Bluejay=c.area_pct["CSH7_Bluejay"],
                         vence_media=c.area_media_ordens_pct.idxmax(), media_CSH6_Bluejay=c.area_media_ordens_pct["CSH6_Bluejay"],
                         media_CSH7_Bluejay=c.area_media_ordens_pct["CSH7_Bluejay"], segundo_media=seg.idxmax(), media_segundo=seg.max(),
                         ordens_CSH6_Bluejay=v.get("CSH6_Bluejay", 0), ordens_CSH7_Bluejay=v.get("CSH7_Bluejay", 0),
                         ordens_outros=60 - v.get("CSH6_Bluejay", 0) - v.get("CSH7_Bluejay", 0)))
    r = pd.DataFrame(rows).round(4)
    r.to_csv(RAIZ / "robustez_radar.csv", index=False)
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
