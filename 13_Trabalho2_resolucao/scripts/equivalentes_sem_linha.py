"""Equivalentes de Thevenin de 60 Hz (seq. + e 0) das barras terminais de uma LT do STB-65,
com a rede SEM CARGAS e SEM A PROPRIA LT (metodo do exemplo do professor, pasta 10).

Partida: stb65_Yn_60Hz_semcargas.mat (GitHub do professor). Remocao exata do quadripolo da LT:
  - serie: Y12 da LT = bloco Yn[de, para] (a LT e o unico circuito entre as duas barras);
  - derivacao: em cada sequencia, resolve-se z (Ohm/km) tal que Zc*sinh(gamma*l) = -1/Y12, com
    y = j*b da geometria real da LT (LINE CONSTANTS do ATP sobre os cartoes LCC do STB-65), e
    Y11 = Y22 = Yc*coth(gamma*l) (pi exato). Retira-se Y11 de cada diagonal e Y12 dos blocos fora dela.
  - Z0/Z1 pela mesma rotina de zcc_60hz.py (Zn = inv(Yn), Fortescue no bloco 3x3).
Validacao: S. Simao (370) - Jaguara (325) contra a Tabela 1 do PDF do professor.

Uso: python equivalentes_sem_linha.py      -> ../equivalentes.csv
"""
import os
import re
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import loadmat

GH = Path(r"C:/ATP/work/T2/gh/EEE457/sistema_teste/STB65_equivalentes")
ATP_REDE = Path(r"C:/ATP/work/T1/ana/stb65_3.atp")      # cartoes LCC do STB-65 (comentados no .atp)
WORK = Path(r"C:/ATP/work/T2/eq")
SOLVER = Path(r"C:/ATP/solver/tpgigm.exe")
OUT = Path(__file__).resolve().parent.parent / "equivalentes.csv"

a_ = np.exp(2j * np.pi / 3)
A = np.array([[1, 1, 1], [1, a_ * a_, a_], [1, a_, a_ * a_]])
AI = np.linalg.inv(A)
W = 2 * np.pi * 60


def cartoes_lcc(de, para):
    """Cartoes de condutor (descomentados) do 1o bloco LCC 'C de -> para' do .atp da rede."""
    L = ATP_REDE.read_text("latin1").splitlines()
    i = next(k for k, l in enumerate(L) if re.match(rf"^C {de} -> {para},", l))
    k = next(k for k in range(i, len(L)) if L[k].startswith("C METRIC")) + 1
    out = []
    while not L[k].startswith("C BLANK CARD ENDING CONDUCTOR"):
        out.append(L[k][2:])
        k += 1
    return out


def line_constants(de, para):
    """r, x, b (Ohm/km, uS/km) de seq. 0 e 1 pelo LINE CONSTANTS do ATP (rho = 1000 Ohm.m, 60 Hz)."""
    WORK.mkdir(parents=True, exist_ok=True)
    nome = f"lc_{de}_{para}"
    L = ["BEGIN NEW DATA CASE", "LINE CONSTANTS", "METRIC"] + cartoes_lcc(de, para) + [
        "BLANK CARD ENDING CONDUCTOR CARDS",
        "    1.E3       60.          111111111111         1.                 1",
        "BLANK CARD ENDING FREQUENCY CARDS", "BLANK CARD ENDING LINE CONSTANT", "BEGIN NEW DATA CASE", "BLANK"]
    (WORK / f"{nome}.atp").write_bytes(("\r\n".join(L) + "\r\n").encode("ascii"))
    env = dict(os.environ, GNUDIR=str(SOLVER.parent) + "\\")
    subprocess.run([str(SOLVER), "both", f"{nome}.atp", "s", "-R"], cwd=WORK, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    lis = (WORK / f"{nome}.lis").read_text("latin1")
    num = lambda s: [float(x) for x in re.findall(r"-?\d\.\d+E[+-]\d+", s)]
    z, p = num(re.search(r"Zero :(.*)", lis)[1]), num(re.search(r"Positive:(.*)", lis)[1])
    return dict(r1=p[5], x1=p[6], b1=p[7] * 1e6, r0=z[5], x0=z[6], b0=z[7] * 1e6)


def z_por_km(Zpi, y, ell):
    """Resolve z tal que sqrt(z/y)*sinh(sqrt(z*y)*ell) = Zpi (Newton, partida z = Zpi/ell)."""
    f = lambda z: np.sqrt(z / y) * np.sinh(np.sqrt(z * y) * ell) - Zpi
    z = Zpi / ell
    for _ in range(50):
        h = 1e-7 * abs(z)
        d = (f(z + h) - f(z)) / h
        dz = f(z) / d
        z -= dz
        if abs(dz) < 1e-12 * abs(z):
            break
    return z


def carregar():
    m = loadmat(GH / "stb65_Yn_60Hz_semcargas.mat")
    no = [str(x[0]) for x in m["no"].ravel()]
    return np.asarray(m["Yn"]), no


def idx(no, barra):
    return [no.index(f"B{barra:04d}{f}") for f in "ABC"]


def zseq(Yn, I):
    Z = np.linalg.inv(Yn)
    return AI @ Z[np.ix_(I, I)] @ A


def remover_lt(Yn, no, de, para, ell, lc):
    i, j = idx(no, de), idx(no, para)
    Y12s = AI @ Yn[np.ix_(i, j)] @ A
    fora = np.abs(Y12s - np.diag(np.diag(Y12s))).max()
    Y11s = np.zeros((3, 3), complex)
    info = dict(Y12_fora_diag_S=fora)
    for s, (b, tag) in enumerate([(lc["b0"], "0"), (lc["b1"], "1"), (lc["b1"], "2")]):
        Zpi = -1 / Y12s[s, s]
        y = 1j * b * 1e-6
        z = z_por_km(Zpi, y, ell)
        zc, th = np.sqrt(z / y), np.sqrt(z * y) * ell
        Y11s[s, s] = 1 / (zc * np.tanh(th))
        if tag != "2":
            info[f"Zserie{tag}"] = Zpi
            info[f"z{tag}_km"] = z
            info[f"Ysh_meio{tag}_S"] = Y11s[s, s] + Y12s[s, s]   # admitancia shunt de cada extremo do pi
    Y11 = A @ Y11s @ AI
    Y12 = Yn[np.ix_(i, j)]
    Y = Yn.copy()
    Y[np.ix_(i, i)] -= Y11
    Y[np.ix_(j, j)] -= Y11
    Y[np.ix_(i, j)] -= Y12
    Y[np.ix_(j, i)] -= Yn[np.ix_(j, i)]
    return Y, info


def linha_csv(caso, barra, Zs, kv=500.0):
    Z0, Z1 = Zs[0, 0], Zs[1, 1]
    off = Zs.copy(); off[[0, 1, 2], [0, 1, 2]] = 0
    return dict(caso=caso, barra=barra, R1_ohm=Z1.real, X1_ohm=Z1.imag, R0_ohm=Z0.real, X0_ohm=Z0.imag,
                L1_mH=Z1.imag / W * 1e3, L0_mH=Z0.imag / W * 1e3, X0_sobre_X1=Z0.imag / Z1.imag,
                Scc3f_MVA=kv ** 2 / abs(Z1), Icc1f_kA=np.sqrt(3) * kv / abs(Z0 + 2 * Z1),
                acopl_seq_ohm=np.abs(off).max())


def main():
    import csv
    Yn, no = carregar()
    rows = []
    # --- validacao: S. Simao - Jaguara (L020 C1, 345 km), Tabela 1 do PDF do professor
    lc = line_constants(325, 370)
    Y, info = remover_lt(Yn, no, 325, 370, 345.0, lc)
    prof = {370: (0.8436, 30.964, 1.3976, 26.365), 325: (1.9128, 60.756, 5.0003, 60.022)}
    print("Validacao S.Simao-Jaguara (sem a L020) | Y12 fora diag = %.1e S" % info["Y12_fora_diag_S"])
    for b in (370, 325):
        r = linha_csv("validacao_sem_L020", b, zseq(Y, idx(no, b)))
        rows.append(r)
        p = prof[b]
        print(f"  {b}: R1 {r['R1_ohm']:.4f} ({p[0]})  X1 {r['X1_ohm']:.3f} ({p[1]})  "
              f"R0 {r['R0_ohm']:.4f} ({p[2]})  X0 {r['X0_ohm']:.3f} ({p[3]})")
    # --- grupo: Pocos de Caldas (102) - Itajuba (1503), 140 km
    lc = line_constants(102, 1503)
    print("LINE CONSTANTS 102-1503:", {k: round(v, 5) for k, v in lc.items()})
    for b in (102, 1503):
        rows.append(linha_csv("com_linha_CSV", b, zseq(Yn, idx(no, b))))
    Y, info = remover_lt(Yn, no, 102, 1503, 140.0, lc)
    print("Y12 fora diag = %.1e S | Zserie1 = %s | Zserie0 = %s" % (
        info["Y12_fora_diag_S"], np.round(info["Zserie1"], 3), np.round(info["Zserie0"], 3)))
    print("z1/km = %s  z0/km = %s (resolvidos com b da geometria)" % (np.round(info["z1_km"], 5), np.round(info["z0_km"], 5)))
    for b in (102, 1503):
        rows.append(linha_csv("sem_linha_PRINCIPAL", b, zseq(Y, idx(no, b))))
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    for r in rows:
        print(f"{r['caso']:22s} {r['barra']:5d}  Z1 = {r['R1_ohm']:8.4f} + j{r['X1_ohm']:8.3f}  "
              f"Z0 = {r['R0_ohm']:8.4f} + j{r['X0_ohm']:8.3f}  Scc = {r['Scc3f_MVA']:6.0f} MVA  "
              f"acopl {r['acopl_seq_ohm']:.2f} ohm")


if __name__ == "__main__":
    main()
