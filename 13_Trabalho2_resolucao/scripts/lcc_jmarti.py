"""Gera e roda casos JMARTI SETUP (LINE CONSTANTS) no ATP para trechos de LT, sem o ATPDraw.

Formato dos cartoes copiado do bloco que o ATPDraw gerou para a LT 122-895 (arquivos da Ana, config. E3,
EPE tab. 4-22):
  condutor: IP(1-3) T/D(4-8) R ohm/km(9-16) IX(17-18) [19-26] DIAM cm(27-34) HORIZ(35-42) VTOWER(43-50) VMID(51-58)
  frequencia: copiados literalmente, so muda a distancia (km, terminando na coluna 52)

Uso como modulo:
  from lcc_jmarti import Condutor, torre_E3, rodar_jmarti
"""
from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path

SOLVER = Path(r"C:\ATP\solver\tpgigm.exe")


@dataclass(frozen=True)
class Condutor:
    fase: int          # 1..n; 0 = para-raios (eliminado)
    td: str            # T/D (texto, como no cartao)
    r: str             # ohm/km (texto)
    ix: int
    diam: float        # cm
    x: float           # m
    h_torre: float     # m
    h_meio: float      # m
    separ_cm: float = 0.0   # feixe regular (campos SEPAR/ALPHA/NB do ATP); nb = 0 -> condutor unico
    alpha: float = 0.0
    nb: int = 0

    def cartao(self) -> str:
        s = (f"{self.fase:3d}{self.td:>5s}{self.r:>8s}{self.ix:2d}{'':8s}"
             f"{_num(self.diam, 8)}{_num(self.x, 8)}{_num(self.h_torre, 8)}{_num(self.h_meio, 8)}")
        if self.nb:
            s += f"{_num(self.separ_cm, 8)}{_num(self.alpha, 6)}{'':6s}{self.nb:2d}"
        return s


def _num(v: float, w: int) -> str:
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    if s.startswith("0."):
        s = s[1:]
    elif s.startswith("-0."):
        s = "-" + s[2:]
    if "." not in s:
        s += "."
    assert len(s) <= w, (v, s)
    return s.rjust(w)


def torre_E3() -> list[Condutor]:
    """Torre do circuito simples 122-895 (E3, 4xGannet), copiada do LCC da Ana; eixo em x = 0.
    Subcondutores em quadrado de 45,72 cm; para-raios: 0,698 ohm/km (x=-6,2) e 4,1889 ohm/km (x=+6,2)."""
    g = dict(td=".3156", r=".0964257", ix=4, diam=2.576)
    pts = {
        1: [(-7.2714, 32.4386, 12.8886), (-7.7286, 32.4386, 12.8886), (-7.7286, 31.9814, 12.4314), (-7.2714, 31.9814, 12.4314)],
        2: [(0.2286, 39.9386, 20.3886), (-0.2286, 39.9386, 20.3886), (-0.2286, 39.4814, 19.9314), (0.2286, 39.4814, 19.9314)],
        3: [(7.7286, 32.4386, 12.8886), (7.2714, 32.4386, 12.8886), (7.2714, 31.9814, 12.4314), (7.7286, 31.9814, 12.4314)],
    }
    c = [Condutor(f, x=x, h_torre=ht, h_meio=hm, **g) for f, l in pts.items() for x, ht, hm in l]
    c.append(Condutor(0, ".5", ".698", 4, 1.33, -6.2, 44.25, 28.61))
    c.append(Condutor(0, ".5", "4.1889", 4, 0.914, 6.2, 44.25, 28.61))
    return c


def deslocar(conds: list[Condutor], dx: float, fase_offset: int) -> list[Condutor]:
    return [replace(c, x=round(c.x + dx, 4), fase=(c.fase + fase_offset if c.fase else 0)) for c in conds]


def _freq_cards(km: float) -> list[str]:
    d = _num(km, 8).strip().rjust(8)  # distancia nas colunas 45-52 (8 caracteres, como no STB-65)
    base = ["    1.E3       60.{0}{1}                 1",
            "    1.E3       60.{0}{1}                 1",
            "    1.E3      0.01{0}{1}         8 10    1"]
    return [b.format(" " * (44 - 18), d) for b in base]


def caso_jmarti(conds: list[Condutor], km: float) -> str:
    nf = max(c.fase for c in conds)
    nomes = "".join(f"IN_{k:03d}OUT{k:03d}" for k in range(1, nf + 1))
    l = ["BEGIN NEW DATA CASE", "JMARTI SETUP", "$ERASE", "BRANCH  " + nomes, "LINE CONSTANTS", "METRIC"]
    l += [c.cartao() for c in conds]
    l += ["BLANK CARD ENDING CONDUCTOR CARDS"] + _freq_cards(km)
    l += ["BLANK CARD ENDING FREQUENCY CARDS", "BLANK CARD ENDING LINE CONSTANT", "DEFAULT",
          "$PUNCH", "BEGIN NEW DATA CASE", "BLANK"]
    for x in l:
        assert len(x) <= 80, (len(x), x)
    return "\r\n".join(l) + "\r\n"


def rodar_jmarti(conds: list[Condutor], km: float, pasta: Path, nome: str) -> Path:
    """Roda o JMARTI SETUP e devolve o caminho do .pch (cartoes -1..-n + matriz Ti)."""
    pasta.mkdir(parents=True, exist_ok=True)
    atp = pasta / f"{nome}.atp"
    atp.write_bytes(caso_jmarti(conds, km).encode("ascii"))
    env = dict(os.environ, GNUDIR=str(SOLVER.parent) + "\\")
    subprocess.run([str(SOLVER), "both", atp.name, "s", "-R"], cwd=pasta, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    pch = pasta / f"{nome}.pch"
    lis = (pasta / f"{nome}.lis").read_text("latin1", errors="replace")
    if "KILL" in lis or not pch.exists():
        m = re.search(r"KILL = \d+\..{0,200}", lis, re.S)
        raise RuntimeError(f"{nome}: JMARTI falhou. {m.group(0) if m else ''}")
    for lixo in list(pasta.glob("*.tmp")) + list(pasta.glob("dum*.bin")) + [pasta / "fort.49", pasta / f"{nome}.dbg"]:
        lixo.unlink(missing_ok=True)
    return pch


def caso_bergeron(conds: list[Condutor], km: float) -> str:
    """LINE CONSTANTS com punch de linha de parametros constantes (Bergeron / modal, Ti real a 60 Hz)."""
    nf = max(c.fase for c in conds)
    nomes = "".join(f"IN_{k:03d}OUT{k:03d}" for k in range(1, nf + 1))
    l = ["BEGIN NEW DATA CASE", "LINE CONSTANTS", "$ERASE", "BRANCH  " + nomes, "METRIC"]
    l += [c.cartao() for c in conds]
    l += ["BLANK CARD ENDING CONDUCTOR CARDS", _freq_cards(km)[0], "$PUNCH",
          "BLANK CARD ENDING FREQUENCY CARDS", "BLANK CARD ENDING LINE CONSTANT", "BEGIN NEW DATA CASE", "BLANK"]
    return "\r\n".join(l) + "\r\n"


def rodar_bergeron(conds: list[Condutor], km: float, pasta: Path, nome: str) -> Path:
    pasta.mkdir(parents=True, exist_ok=True)
    atp = pasta / f"{nome}.atp"
    atp.write_bytes(caso_bergeron(conds, km).encode("ascii"))
    env = dict(os.environ, GNUDIR=str(SOLVER.parent) + "\\")
    subprocess.run([str(SOLVER), "both", atp.name, "s", "-R"], cwd=pasta, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    pch = pasta / f"{nome}.pch"
    lis = (pasta / f"{nome}.lis").read_text("latin1", errors="replace")
    if "KILL" in lis or not pch.exists():
        raise RuntimeError(f"{nome}: Bergeron falhou.")
    for lixo in list(pasta.glob("*.tmp")) + list(pasta.glob("dum*.bin")) + [pasta / "fort.49", pasta / f"{nome}.dbg"]:
        lixo.unlink(missing_ok=True)
    return pch
