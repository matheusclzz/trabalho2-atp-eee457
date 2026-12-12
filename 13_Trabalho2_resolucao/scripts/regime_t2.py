"""Conferencia de regime (Ferranti em vazio) de cada cenario: ATP x quadripolo exato em Python.

Disjuntores fechados desde t = -1 s (regime fasorial inicial do ATP). Python: seq. positiva com z1, y1 do cenario
(Desafio2 para os LPNE; LINE CONSTANTS para a linha atual) e o equivalente Z1 da fonte em serie:
  V_aberto / E = 1 / (A + Zs C),  V_barra / E = A / (A + Zs C).
Saida: ../regime.csv. Limite: 2 % (CLAUDE_T2.md; acima disso -> Bergeron).

Uso: python regime_t2.py [--eq sem_linha_PRINCIPAL] [cenarios...]   (sem cenarios: atual + todos os .lin)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import atp_run
import montar_t2 as m
import pl4
from rodar_t2 import NOS, VB, WORK, linha_do_cenario

ELL = 140.0


def z1y1(cen):
    if cen == "atual":
        return 0.02285 + 0.35194j, 4.72111e-6j        # LINE CONSTANTS da geometria F2 (equivalentes_sem_linha.py)
    v = pd.read_csv(m.RAIZ / "validacao_lcc.csv").set_index("cenario").loc[cen]
    return v.r1_desafio2 + 1j * v.x1_desafio2, 1j * v.b1_desafio2 * 1e-6


def python_ferranti(cen, eq):
    z, y = z1y1(cen)
    g, zc = np.sqrt(z * y), np.sqrt(z / y)
    A, C = np.cosh(g * ELL), np.sinh(g * ELL) / zc
    out = {}
    for caso, barra in (("A", 102), ("B", 1503)):
        zs = eq[barra]["R1_ohm"] + 1j * eq[barra]["X1_ohm"]
        d = A + zs * C
        out[caso] = dict(fonte=abs(A / d), aberto=abs(1 / d))
    return out, abs(1 / A)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cenarios", nargs="*")
    ap.add_argument("--eq", default="sem_linha_PRINCIPAL")
    a = ap.parse_args()
    cens = a.cenarios or ["atual"] + sorted(p.stem for p in (WORK / "lcc").glob("*.lin"))
    eq = m.equivalentes(a.eq)
    atps = [m.montar(WORK / "regime" / c / f"{c}.atp", linha_do_cenario(c), -1.0, -1.0, tmax=0.05, eq_caso=a.eq)
            for c in cens]
    pl4s = atp_run.rodar_lote(atps, paralelos=6)
    rows = []
    for c, p in zip(cens, pl4s):
        t, s, _ = pl4.ler_pl4(p)
        k = t > t[-1] - 1 / 60
        py, ferr = python_ferranti(c, eq)
        for caso, n in NOS.items():
            for papel in ("fonte", "aberto"):
                atp = np.mean([np.abs(s[f"v:{n[papel]}{f}"][k]).max() for f in "ABC"]) / VB
                rows.append(dict(cenario=c, eq=a.eq, caso=caso, lado=n["lado"], no=papel, atp_pu=atp,
                                 python_pu=py[caso][papel], desvio_pct=100 * (atp / py[caso][papel] - 1),
                                 ferranti_linha_1_sobre_A=ferr))
    df = pd.DataFrame(rows)
    df.round(5).to_csv(m.RAIZ / "regime.csv", index=False)
    piv = df[df.no == "aberto"].pivot_table(index="cenario", columns="caso", values=["atp_pu", "desvio_pct"])
    print(piv.round(4).to_string())
    print("max |desvio| = %.3f %%" % df.desvio_pct.abs().max())


if __name__ == "__main__":
    main()
