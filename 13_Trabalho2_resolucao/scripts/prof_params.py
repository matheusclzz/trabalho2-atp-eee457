"""Parametros unitarios das configuracoes do Trabalho 1 pelo METODO DO PROFESSOR
(repo acslima/EEE457, aplicativo-lt/lt_core.py -> line_cable_param.czyl_overhead_bundled).

Dados, todos do repositorio do professor / da nota EPE que ele indicou:
  - cabos de fase: condutores-caa.csv (raio externo, raio da alma, Rcc a 20 C, peso, RTS classe A);
  - flecha das fases: catenaria, 20 % da RTS (condicao EDS da EPE), vao medio 500 m (EPE, Tab. 3-5);
  - para-raios: 3/8" EHS do app (r = 4,57 mm, Rcc = 4,19 ohm/km), catenaria a 25 % da RTS;
  - altura media = altura de fixacao - (2/3) flecha (convencao do app);
  - solo 1000 ohm.m, 60 Hz (padrao do app);
  - geometria (x, y de fixacao) das figuras da EPE; feixe 500CSH7 = eliptico (a, b) do app.

Uso: python prof_params.py   -> imprime e grava prof_params.csv
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2] / "08_Github_da_disciplina" / "repo_EEE457"
sys.path[:0] = [str(REPO), str(REPO / "aplicativo-lt")]
import lt_core as L  # noqa: E402

VAO = 500.0
OMEGA = 2 * np.pi * 60
RHO = 1000.0
TAB = L.load_conductor_table(REPO / "aplicativo-lt" / "condutores-caa.csv")


def cabo(nome):
    return L.conductor_props(TAB[TAB["Nome comercial"] == nome].iloc[0], temp_c=20.0)


def flecha_fase(p):
    return L.sag_from_tension(VAO, p["peso"], 0.20 * p["rts"])[0]


FLECHA_PR = L.ground_wire_sag(VAO)[0]


def quadrado(s):
    h = s / 2
    return [(h, h), (-h, h), (-h, -h), (h, -h)]


def eliptico(nb, a, b):
    return [tuple(v) for v in L.elliptical_bundle_offsets(nb, a, b)]


# --- geometrias: lista de (x_centro, y_fixacao, offsets) por fase, na ordem C1-A,B,C, C2-A,B,C; + para-raios ---
def torre_cst3(dx=0.0):
    topo = 44.25
    of = quadrado(0.4572)
    fases = [(dx - 7.5, topo - 12.04, of), (dx, topo - 4.54, of), (dx + 7.5, topo - 12.04, of)]
    return fases, [(dx - 6.2, topo), (dx + 6.2, topo)]


def torre_csh7(dx=0.0):
    topo = 45.8
    lat, cen = eliptico(6, 1.05, 1.5011), eliptico(6, 0.48, 0.8025)
    fases = [(dx - 6.5, topo - 9.0, lat), (dx, topo - 9.0, cen), (dx + 6.5, topo - 9.0, lat)]
    return fases, [(dx - 15.0, topo), (dx + 15.0, topo)]


def torre_cdv4():
    topo = 68.25
    of = quadrado(1.1)
    niveis = [(topo - 9.2, 7.6), (topo - 20.2, 7.9), (topo - 31.2, 8.7)]
    fases = [(-x, h, of) for h, x in niveis] + [(x, h, of) for h, x in niveis]
    return fases, [(-10.0, topo), (10.0, topo)]


def corredor(torre):
    f1, p1 = torre(-20.0)
    f2, p2 = torre(20.0)
    return f1 + f2, p1 + p2


CONFIGS = {
    "500CST3 4xGannet": (lambda: torre_cst3(), "GANNET", 1),
    "500CSH7 6xRail": (lambda: torre_csh7(), "RAIL", 1),
    "500CDV4 4xRail": (torre_cdv4, "RAIL", 2),
    "corredor 2x500CST3": (lambda: corredor(torre_cst3), "GANNET", 2),
    "corredor 2x500CSH7": (lambda: corredor(torre_csh7), "RAIL", 2),
}


def coordenadas(fases, prs, f_fase, f_pr):
    xs, ys = [], []
    for xc, yf, offs in fases:
        for dx, dy in offs:
            xs.append(xc + dx)
            ys.append(yf - 2 / 3 * f_fase + dy)
    for xg, yg in prs:
        xs.append(xg)
        ys.append(yg - 2 / 3 * f_pr)
    return np.array(xs), np.array(ys)


def calcular(nome):
    geo, nomecabo, ncirc = CONFIGS[nome]
    fases, prs = geo()
    p = cabo(nomecabo)
    ff = flecha_fase(p)
    x, y = coordenadas(fases, prs, ff, FLECHA_PR)
    nb = len(fases[0][2])
    Z, Y = L.line_parameters(OMEGA, x, y, RHO, p, len(prs), nb)
    r = L.multi_circuit_sequence_analysis(Z, Y, 500.0, ncirc)
    c1 = r["per_circuit"][0]
    out = {"config": nome, "flecha_fase_m": round(ff, 2), "flecha_pr_m": round(FLECHA_PR, 2),
           "r1": c1["z1"].real, "x1": c1["z1"].imag, "b1": c1["y1"].imag * 1e6,
           "r0": c1["z0"].real, "x0": c1["z0"].imag, "b0": c1["y0"].imag * 1e6}
    if ncirc == 2:
        out.update(r0m=r["M0"][0, 1].real * 1000, x0m=r["M0"][0, 1].imag * 1000,
                   b0m=r["N0"][0, 1].imag * 1e9)
    return out, (Z, Y, x, y, p, nb)


if __name__ == "__main__":
    linhas = []
    for nome in CONFIGS:
        o, _ = calcular(nome)
        linhas.append(o)
        print(f"{nome:22s} flecha {o['flecha_fase_m']:5.2f}/{o['flecha_pr_m']:4.2f} m  "
              f"r1 {o['r1']:.4f} x1 {o['x1']:.4f} b1 {o['b1']:.3f}  r0 {o['r0']:.4f} x0 {o['x0']:.4f} b0 {o['b0']:.3f}"
              + (f"  r0m {o['r0m']:.4f} x0m {o['x0m']:.4f} b0m {o['b0m']:.3f}" if "x0m" in o else ""))
    with open(Path(__file__).resolve().parent.parent / "prof_params.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=sorted({k for l in linhas for k in l}, key=lambda k: list(linhas[-1]).index(k) if k in linhas[-1] else 99))
        w.writeheader()
        w.writerows(linhas)
