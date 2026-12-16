"""Conferencias independentes do ATP (auditoria de 15/12/2026).

1. Constantes de linha proprias (Carson com profundidade complexa de Deri, impedancia interna por Bessel, subcondutores
   explicitos, para-raios continuos) x LINE CONSTANTS do ATP                        -> ../auditoria_constantes.csv
2. Regime de (f) so com componentes simetricas (falta A-terra franca no terminal aberto, quadripolo exato de seq. 0/1,
   equivalentes) x ATP (oscilacao_vencedor.csv), 500CSH6 6xBluejay                  -> ../auditoria_regime_f.csv
"""
import numpy as np
import pandas as pd
from scipy.special import iv, kv

import lpne_lcc as L
import montar_t2 as m

W, MU, E0, ELL = 2 * np.pi * 60, 4e-7 * np.pi, 8.854187817e-12, 140.0
a = np.exp(2j * np.pi / 3)


def z_interna(rin, rout, rdc):
    rho = rdc * np.pi * (rout ** 2 - rin ** 2)
    k = np.sqrt(1j * W * MU / rho)
    if rin < 1e-6:
        return rho * k / (2 * np.pi * rout) * iv(0, k * rout) / iv(1, k * rout)
    p, q = k * rin, k * rout
    return rho * k / (2 * np.pi * rout) * (iv(0, q) * kv(1, p) + kv(0, q) * iv(1, p)) / (iv(1, q) * kv(1, p) - iv(1, p) * kv(1, q))


def constantes(conds, rho=1000.0):
    g = []
    for c in conds:
        ro = c.diam / 200
        g.append((c.fase, ro * (1 - 2 * float(c.td)), ro, float(c.r) / 1e3, c.x, c.h_torre / 3 + 2 * c.h_meio / 3))
    n, p = len(g), np.sqrt(rho / (1j * W * MU))
    Z, P = np.zeros((n, n), complex), np.zeros((n, n))
    for i, u in enumerate(g):
        for j, v in enumerate(g):
            if i == j:
                Z[i, i] = z_interna(u[1], u[2], u[3]) + 1j * W * MU / 2 / np.pi * np.log(2 * (u[5] + p) / u[2])
                P[i, i] = np.log(2 * u[5] / u[2])
            else:
                d = np.hypot(u[4] - v[4], u[5] - v[5])
                Z[i, j] = 1j * W * MU / 2 / np.pi * np.log(np.sqrt((u[5] + v[5] + 2 * p) ** 2 + (u[4] - v[4]) ** 2) / d)
                P[i, j] = np.log(np.hypot(u[4] - v[4], u[5] + v[5]) / d)
    T = np.zeros((n, 3))
    for i, u in enumerate(g):
        if u[0]:
            T[i, u[0] - 1] = 1
    Zf = np.linalg.inv(T.T @ np.linalg.inv(Z) @ T)
    Cf = T.T @ np.linalg.inv(P / (2 * np.pi * E0)) @ T
    media = lambda M: (np.trace(M) / 3, (M.sum() - np.trace(M)) / 6)
    (zs, zm), (cs, cm) = media(Zf), media(Cf)
    z1, z0 = (zs - zm) * 1e3, (zs + 2 * zm) * 1e3
    return dict(r1=z1.real, x1=z1.imag, b1=W * (cs - cm) * 1e9, r0=z0.real, x0=z0.imag, b0=W * (cs + 2 * cm) * 1e9)


def main():
    v = pd.read_csv(m.RAIZ / "validacao_lcc.csv").set_index("cenario")
    rows, K = [], {}
    for c, r in v.iterrows():
        K[c] = constantes(L.geometria(r.config, r.cabo.split("x")[1].strip(), r.R_sub_ohm_km))
        rows.append(dict(cenario=c, **{f"{k}_proprio": x for k, x in K[c].items()},
                         **{f"{k}_dif_atp_pct": 100 * (x / r[f"{k}_atp"] - 1) for k, x in K[c].items()}))
    d = pd.DataFrame(rows).round(5)
    d.to_csv(m.RAIZ / "auditoria_constantes.csv", index=False)
    print("max |dif| proprio x ATP (%):", {k: round(d[f"{k}_dif_atp_pct"].abs().max(), 3) for k in ("r1", "x1", "b1", "r0", "x0", "b0")})

    k = K["CSH6_Bluejay"]
    eq = m.equivalentes()[1503]
    Zs = {1: eq["R1_ohm"] + 1j * eq["X1_ohm"], 0: eq["R0_ohm"] + 1j * eq["X0_ohm"]}
    Q = {}
    for s in (0, 1):
        z, y = k[f"r{s}"] + 1j * k[f"x{s}"], 1j * k[f"b{s}"] * 1e-6
        t, zc = np.sqrt(z * y) * ELL, np.sqrt(z / y)
        A, B, C = np.cosh(t), zc * np.sinh(t), np.sinh(t) / zc
        Q[s] = (A, B, C, 1 / (A + Zs[s] * C), (B + Zs[s] * A) / (A + Zs[s] * C))
    If = Q[1][3] / (2 * Q[1][4] + Q[0][4])
    Vr = np.array([-Q[0][4] * If, Q[1][3] - Q[1][4] * If, -Q[1][4] * If])                       # seq. 0, 1, 2
    Vs = np.array([E - Zs[s] * (Q[s][2] * Vr[i] + Q[s][0] * If) for i, (s, E) in enumerate(((0, 0), (1, 1), (1, 0)))])
    F = np.array([[1, 1, 1], [1, a * a, a], [1, a, a * a]])
    o = pd.read_csv(m.RAIZ / "oscilacao_vencedor.csv")
    rows = []
    for no, V in (("aberto", F @ Vr), ("fonte", F @ Vs)):
        for i, f in ((1, "B"), (2, "C")):
            atp = o[(o["item"] == "f") & (o.no == no) & (o.fase == f)].regime_60Hz_pu.iloc[0]
            rows.append(dict(no=no, fase=f, simetricas_pu=abs(V[i]), atp_pu=atp, dif_pu=abs(V[i]) - atp))
    d = pd.DataFrame(rows).round(4)
    d.to_csv(m.RAIZ / "auditoria_regime_f.csv", index=False)
    print(d.to_string(index=False))


if __name__ == "__main__":
    main()
