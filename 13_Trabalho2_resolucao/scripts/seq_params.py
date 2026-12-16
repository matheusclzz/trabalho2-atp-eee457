"""Parametros de sequencia a 60 Hz (LINE CONSTANTS do ATP) de uma geometria, por circuito, + mutua de seq. zero.

Para n = 3: imprime r1 x1 b1 r0 x0 b0 (a linha 'Zero :' / 'Positive:' do ATP).
Para n = 6: le as matrizes de componentes simetricas (2 circuitos) e devolve proprias e mutua zero-zero.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from lcc_jmarti import SOLVER

PASTA = Path(r"C:\ATP\work\T1\lcc\seq")


def _rodar(conds, nome):
    PASTA.mkdir(parents=True, exist_ok=True)
    L = ["BEGIN NEW DATA CASE", "LINE CONSTANTS", "METRIC"] + [c.cartao() for c in conds]
    L += ["BLANK CARD ENDING CONDUCTOR CARDS",
          "    1.E3       60.          111111111111         1.                 1",
          "BLANK CARD ENDING FREQUENCY CARDS", "BLANK CARD ENDING LINE CONSTANT", "BEGIN NEW DATA CASE", "BLANK"]
    (PASTA / f"{nome}.atp").write_bytes(("\r\n".join(L) + "\r\n").encode("ascii"))
    env = dict(os.environ, GNUDIR=str(SOLVER.parent) + "\\")
    subprocess.run([str(SOLVER), "both", f"{nome}.atp", "s", "-R"], cwd=PASTA, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return (PASTA / f"{nome}.lis").read_text("latin1", errors="replace")


def _num(s):
    return [float(x) for x in re.findall(r"-?\d\.\d+E[+-]\d+", s)]


def seq(conds, nome):
    lis = _rodar(conds, nome)
    out = {}
    z = re.search(r"Zero :(.*)", lis)
    p = re.search(r"Positive:(.*)", lis)
    if z and p:
        zz, pp = _num(z[1]), _num(p[1])
        out.update(r1=pp[5], x1=pp[6], b1=pp[7] * 1e6, r0=zz[5], x0=zz[6], b0=zz[7] * 1e6)
    if max(c.fase for c in conds) == 6:
        out.update(_mutua(lis))
    return out


def _matriz_simetrica(lis, titulo):
    """Le a ultima matriz de componentes simetricas com esse titulo: lista de linhas (real, imag)."""
    k = lis.rfind(titulo)
    linhas = lis[k:].splitlines()[2:]
    reais, imags, i = [], [], 0
    while i < len(linhas):
        l = linhas[i]
        if re.match(r"^\s+[012]\s+-?\d", l):
            reais.append(_num(l))
            imags.append(_num(linhas[i + 1]))
            i += 2
            continue
        if re.search(r"[A-Za-z]", l):
            break
        i += 1
    return reais, imags


def _mutua(lis):
    zr, zi = _matriz_simetrica(lis, "Impedance matrix,  in units of Ohms/kmeter  for symmetrical components")
    br, _ = _matriz_simetrica(lis, "Susceptance matrix,  in units of  [mhos/kmeter ]  for symmetrical components")
    # ordem das linhas: (0,1,2) circ 1, (0,1,2) circ 2 -> linha 3, coluna 0 = mutua zero-zero
    return dict(r0m=zr[3][0], x0m=zi[3][0], b0m=br[3][0] * 1e6, x0_c1=zi[0][0], r0_c1=zr[0][0])
