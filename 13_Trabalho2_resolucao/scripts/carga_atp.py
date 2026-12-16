"""Criterios (b) perfil de tensao e (c) perdas simulados no ATP, com a linha carregada (conferencia do Python).

Circuito (so a linha, como nos criterios de cinco_criterios.md): fonte ideal de 1 pu em Pocos -> LT (os mesmos
4 trechos JMarti dos transitorios) -> carga de impedancia constante em Itajuba, dimensionada para 921 MW com
fp 0,92 indutivo a 1 pu (R e L em paralelo por fase). Regime permanente (Tstart = -1 s).
ATP: |Vr| no terminal de carga; Ps e Pr pela media de v.i num ciclo (chaves fechadas com saida de corrente).
Python: o mesmo circuito pelo quadripolo exato (Vs = 1 pu, carga Y; Vr = Vs/(A + B Y)).
Modelos de linha: JMarti (os mesmos 4 trechos dos transitorios) e Bergeron (LINE CONSTANTS a 60 Hz, mesma
geometria, cabos e transposicao). O JMarti reproduz |Vr|, mas nao as perdas de 60 Hz (~0,5 % da potencia, abaixo
da precisao do ajuste em frequencia; chega a dar perdas negativas), por isso as perdas sao conferidas em Bergeron.
Potencias lidas da solucao fasorial de regime do .lis ("Output for steady-state phasor switch currents").
Saida: ../carga_atp.csv
"""
import os
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

import atp_run
import lcc_jmarti as lj
import lpne_lcc as lpne
import montar_t2 as m
import pl4
from regime_t2 import z1y1
from rodar_t2 import WORK, linha_do_cenario

V, P, FP, ELL = 500e3, 921e6, 0.92, 140.0
Q = P * np.tan(np.arccos(FP))
R_CARGA, X_CARGA = V ** 2 / P, V ** 2 / Q            # ohm por fase (paralelo), a 1 pu
L_CARGA_mH = X_CARGA / (2 * np.pi * 60) * 1e3
MAPA = {"B0102": "SLINH", "T0071": "ST071", "T0072": "ST072", "T0073": "ST073", "B1503": "RLINH"}


def chave_i(n1, n2):
    return f"  {n1:6s}{n2:6s}{m._campo(-1.0, 10)}{m._campo(1.0, 10)}" + " " * 45 + "1"


def montar(saida: Path, linha: str):
    L = ["BEGIN NEW DATA CASE", "C T2 - linha carregada (921 MW, fp 0,92), gerado por carga_atp.py",
         "EXACT PHASOR EQUIVALENT", "$DUMMY, XYZ000", "C  dT  >< Tmax >< Xopt >< Copt ><Epsiln>",
         f"{m._campo(2e-6, 8)}{m._campo(0.05, 8)}" + " " * 18 + "1.E-12",
         "    1000       5       1       1       0       0       0       1       0", "/BRANCH"]
    L += m.renomear(linha, MAPA).splitlines()
    for f in "ABC":
        L.append(f"  RCARG{f}" + " " * 18 + m._campo(R_CARGA, 6))
        L.append(f"  RCARG{f}" + " " * 24 + m._campo(L_CARGA_mH, 6))
    L += ["/SWITCH"] + [chave_i(f"SFONT{f}", f"SLINH{f}") for f in "ABC"] + [chave_i(f"RLINH{f}", f"RCARG{f}") for f in "ABC"]
    L += ["/SOURCE"] + m.fonte("SFONT")
    L += ["/OUTPUT", "  SFONTASFONTBSFONTCRCARGARCARGBRCARGC",
          "BLANK BRANCH", "BLANK SWITCH", "BLANK SOURCE", "BLANK OUTPUT", "BLANK PLOT", "BEGIN NEW DATA CASE", "BLANK"]
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_bytes(("\r\n".join(L) + "\r\n").encode("latin1"))
    return saida


def _bergeron_pch(cards, km, nome):
    pasta = WORK / "berg"
    pasta.mkdir(parents=True, exist_ok=True)
    L = ["BEGIN NEW DATA CASE", "LINE CONSTANTS", "$ERASE", "BRANCH  IN_001OUT001IN_002OUT002IN_003OUT003", "METRIC"]
    L += cards + ["BLANK CARD ENDING CONDUCTOR CARDS", lj._freq_cards(km)[0], "$PUNCH",
                  "BLANK CARD ENDING FREQUENCY CARDS", "BLANK CARD ENDING LINE CONSTANT", "BEGIN NEW DATA CASE", "BLANK"]
    (pasta / f"{nome}.atp").write_bytes(("\r\n".join(L) + "\r\n").encode("ascii"))
    env = dict(os.environ, GNUDIR=str(lj.SOLVER.parent) + "\\")
    subprocess.run([str(lj.SOLVER), "both", f"{nome}.atp", "s", "-R"], cwd=pasta, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return (pasta / f"{nome}.pch").read_text("latin1")


def linha_bergeron(cen):
    if cen == "atual":
        from equivalentes_sem_linha import cartoes_lcc
        cards = cartoes_lcc(102, 1503)
    else:
        v = pd.read_csv(m.RAIZ / "validacao_lcc.csv").set_index("cenario").loc[cen]
        cards = [c.cartao() for c in lpne.geometria(v.config, v.cabo.split("x")[1].strip(), v.R_sub_ohm_km)]
    blocos = []
    for k, (km, de, para, ordem) in enumerate(lpne.TRECHOS):
        pch = _bergeron_pch(cards, km, f"{cen}_{k + 1}")
        for pos, ph in enumerate(ordem, start=1):
            pch = pch.replace(f"IN_{pos:03d}", f"{de}{ph}").replace(f"OUT{pos:03d}", f"{para}{ph}")
        blocos.append(pch.rstrip())
    return "\n".join(blocos)


def potencias_lis(lis):
    txt = Path(lis).read_text("latin1")
    blk = txt[txt.index("Output for steady-state phasor switch currents."):]
    ps = pr = 0.0
    for l in blk.splitlines()[2:8]:
        c = l.split()
        if c[0].startswith("SFONT"):
            ps += float(c[6])
        elif c[0].startswith("RLINH"):
            pr += float(c[6])
    return ps / 1e6, pr / 1e6


def python(cen):
    z, y = z1y1(cen)
    g, zc = np.sqrt(z * y), np.sqrt(z / y)
    A, B, C = np.cosh(g * ELL), zc * np.sinh(g * ELL), np.sinh(g * ELL) / zc
    Vs = V / np.sqrt(3)
    Yc = 1 / R_CARGA + 1 / (1j * X_CARGA)
    Vr = Vs / (A + B * Yc)
    Ir = Yc * Vr
    Is = C * Vr + A * Ir
    return abs(Vr) / Vs, 3 * (Vs * np.conj(Is)).real / 1e6, 3 * (Vr * np.conj(Ir)).real / 1e6


def main():
    cens = ["atual"] + sorted(p.stem for p in (WORK / "lcc").glob("*.lin") if "_2" not in p.stem)
    VB = V * np.sqrt(2 / 3)
    res = {}
    for modelo in ("jmarti", "bergeron"):
        atps = [montar(WORK / "carga" / modelo / c / f"{c}.atp",
                       linha_do_cenario(c) if modelo == "jmarti" else linha_bergeron(c)) for c in cens]
        pl4s = atp_run.rodar_lote(atps, paralelos=6)
        for c, a, p in zip(cens, atps, pl4s):
            t, s, _ = pl4.ler_pl4(p)
            k = t > t[-1] - 1 / 60
            vr = np.mean([np.abs(s[f"v:RCARG{f}"][k]).max() for f in "ABC"]) / VB
            ps, pr = potencias_lis(a.with_suffix(".lis"))
            res[(c, modelo)] = (vr, ps, pr)
    rows = []
    for c in cens:
        vr_py, ps_py, pr_py = python(c)
        vj, psj, prj = res[(c, "jmarti")]
        vb, psb, prb = res[(c, "bergeron")]
        rows.append(dict(cenario=c, Vr_python_pu=vr_py, Vr_jmarti_pu=vj, Vr_bergeron_pu=vb,
                         dV_python_pct=100 * (1 - vr_py) / vr_py, dV_bergeron_pct=100 * (1 - vb) / vb,
                         perdas_python_MW=ps_py - pr_py, perdas_bergeron_MW=psb - prb, perdas_jmarti_MW=psj - prj,
                         Pr_bergeron_MW=prb, desvio_Vr_jmarti_pct=100 * (vj / vr_py - 1),
                         desvio_Vr_bergeron_pct=100 * (vb / vr_py - 1),
                         desvio_perdas_bergeron_pct=100 * ((psb - prb) / (ps_py - pr_py) - 1)))
    df = pd.DataFrame(rows)
    df.round(4).to_csv(m.RAIZ / "carga_atp.csv", index=False)
    print(df.round(3).to_string(index=False))
    print("max |desvio| Vr: JMarti %.3f %%, Bergeron %.3f %%; perdas Bergeron %.2f %%" % (
        df.desvio_Vr_jmarti_pct.abs().max(), df.desvio_Vr_bergeron_pct.abs().max(), df.desvio_perdas_bergeron_pct.abs().max()))


if __name__ == "__main__":
    main()
