"""Roda .atp no tpgigm (cada caso na sua propria pasta: o solver cria temporarios com nomes fixos)."""
from __future__ import annotations

import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SOLVER = Path(r"C:\ATP\solver\tpgigm.exe")


def rodar(atp: Path) -> Path:
    atp = Path(atp)
    env = dict(os.environ, GNUDIR=str(SOLVER.parent) + "\\")
    subprocess.run([str(SOLVER), "both", atp.name, "s", "-R"], cwd=atp.parent, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    lis = atp.with_suffix(".lis")
    texto = lis.read_text("latin1", errors="replace") if lis.exists() else ""
    m = re.search(r"KILL = \d+\..{0,160}", texto, re.S)
    if m or not atp.with_suffix(".pl4").exists() or atp.with_suffix(".pl4").stat().st_size == 0:
        raise RuntimeError(f"{atp.name}: falhou. {m.group(0) if m else 'sem .pl4'}")
    for lixo in list(atp.parent.glob("*.tmp")) + list(atp.parent.glob("dum*.bin")) + \
            [atp.parent / "fort.49", atp.with_suffix(".dbg")]:
        lixo.unlink(missing_ok=True)
    return atp.with_suffix(".pl4")


def rodar_lote(atps: list[Path], paralelos: int = 4) -> list[Path]:
    with ThreadPoolExecutor(paralelos) as ex:
        return list(ex.map(rodar, atps))
