"""Monta o .atp do T2 no formato do exemplo do professor (pasta 10, STB65_energ_SSimao_Jaguara):
dois casos independentes no mesmo arquivo.

  Caso A (energiza por Pocos):   AFONT -[eq. Pocos]- APOCS -[disj]- APLTX ===LT=== AIABR (Itajuba aberto)
  Caso B (energiza por Itajuba): BFONT -[eq. Itajuba]- BITAJ -[disj]- BILTX ===LT=== BPABR (Pocos aberto)

A LT entra como texto de 4 blocos JMarti (trechos 1/6-1/3-1/3-1/6 com transposicao embutida na ordem dos nos),
escritos com os nos do STB-65: B0102 (Pocos), T0071..T0073 (internos), B1503 (Itajuba).
Item (f): curto franco fase A-terra no terminal aberto, fechado desde t = -1 s.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ATP_REDE = Path(r"C:/ATP/work/T1/ana/stb65_3.atp")
W = 2 * 3.141592653589793 * 60
VPICO = 408248.29

MAPA_A = {"B0102": "APLTX", "T0071": "AT071", "T0072": "AT072", "T0073": "AT073", "B1503": "AIABR"}
MAPA_B = {"B0102": "BPABR", "T0071": "BT071", "T0072": "BT072", "T0073": "BT073", "B1503": "BILTX"}


def bloco_linha_atual() -> str:
    """Os 4 blocos JMarti da LT 102-1503 (STB-65, F2 3xRail) do .atp da rede completa."""
    L = ATP_REDE.read_text("latin1").splitlines()
    ini = next(i for i, l in enumerate(L) if l.startswith("C 102 -> 1503,"))
    fim = next(i for i in range(ini, len(L)) if re.match(r"^C \d+ -> \d+,", L[i]) and "102 -> 1503" not in L[i])
    return "\n".join(L[ini:fim])


def renomear(bloco: str, mapa: dict) -> str:
    for a, b in mapa.items():
        bloco = bloco.replace(a, b)
    return bloco


def equivalentes(caso="sem_linha_PRINCIPAL") -> dict:
    eq = {}
    with open(RAIZ / "equivalentes.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["caso"] == caso:
                eq[int(r["barra"])] = {k: float(r[k]) for k in ("R1_ohm", "X1_ohm", "R0_ohm", "X0_ohm")}
    return eq


def _campo(v, w):
    for d in range(6, -1, -1):
        s = f"{v:.{d}f}"
        if len(s) <= w:
            return s.rjust(w)
    raise ValueError(v)


def linerl3s(n1, n2, e):
    """LINERL3S (tipos 51-53), Length = 1 m: R0/L0 e R+/L+ em ohm e mH (XOPT = 0)."""
    l0, l1 = e["X0_ohm"] / W * 1e3, e["X1_ohm"] / W * 1e3
    return [f"51{n1}A{n2}A" + " " * 12 + _campo(e["R0_ohm"], 6) + _campo(l0, 12),
            f"52{n1}B{n2}B" + " " * 12 + _campo(e["R1_ohm"], 6) + _campo(l1, 12),
            f"53{n1}C{n2}C "]


def chave(n1, n2, tcl, top=1.0):
    return f"  {n1:6s}{n2:6s}{_campo(tcl, 10)}{_campo(top, 10)}" + " " * 45 + "0"


def fonte(n):
    """Cartoes do exemplo do professor (AC3PH 408 248,29 V, 60 Hz, Tstart = -1 s), so com o no trocado."""
    return [f"14{n}A 0 408248.29       60.                                     -1.        1.",
            f"14{n}B 0 408248.29       60.     -120.                           -1.        1.",
            f"14{n}C 0 408248.29       60.      120.                           -1.        1."]


def montar(saida: Path, linha: str, tcl_A: float, tcl_B: float, falta=False, tmax=0.06,
           eq_caso="sem_linha_PRINCIPAL", dt=2e-6, iplot=5) -> Path:
    eq = equivalentes(eq_caso)
    tA = [tcl_A] * 3 if isinstance(tcl_A, (int, float)) else list(tcl_A)
    tB = [tcl_B] * 3 if isinstance(tcl_B, (int, float)) else list(tcl_B)
    L = ["BEGIN NEW DATA CASE", "C T2 EEE457 - LT 500 kV Pocos de Caldas (102) - Itajuba (1503), gerado por montar_t2.py",
         "EXACT PHASOR EQUIVALENT", "$DUMMY, XYZ000",
         "C  dT  >< Tmax >< Xopt >< Copt ><Epsiln>",
         f"{_campo(dt, 8)}{_campo(tmax, 8)}" + " " * 18 + "1.E-12",
         f"    1000{iplot:8d}       1       1       0       0       0       1       0",
         "/BRANCH"]
    L += linerl3s("AFONT", "APOCS", eq[102]) + linerl3s("BFONT", "BITAJ", eq[1503])
    L += renomear(linha, MAPA_A).splitlines() + renomear(linha, MAPA_B).splitlines()
    L += ["/SWITCH"]
    L += [chave(f"APOCS{f}", f"APLTX{f}", t) for f, t in zip("ABC", tA)]
    L += [chave(f"BITAJ{f}", f"BILTX{f}", t) for f, t in zip("ABC", tB)]
    if falta:
        L += [chave("AIABRA", "", -1.0), chave("BPABRA", "", -1.0)]
    L += ["/SOURCE"] + fonte("AFONT") + fonte("BFONT")
    L += ["/OUTPUT",
          "  APOCSAAPOCSBAPOCSCAIABRAAIABRBAIABRCBITAJABITAJBBITAJCBPABRABPABRBBPABRC",
          "BLANK BRANCH", "BLANK SWITCH", "BLANK SOURCE", "BLANK OUTPUT", "BLANK PLOT",
          "BEGIN NEW DATA CASE", "BLANK"]
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_bytes(("\r\n".join(L) + "\r\n").encode("latin1"))
    return saida
