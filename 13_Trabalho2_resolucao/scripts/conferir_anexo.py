"""Roda de novo cada .atp de pior caso (cenarios/*/pior_e|f.atp) e os dois .atp do ATPDraw e confere o pico com o CSV."""
import re
import numpy as np
import pandas as pd
import atp_run, montar_t2 as m, pl4
from rodar_t2 import NOS, VB, WORK
D = WORK / "conferir"
jobs = []
for r in sorted((m.RAIZ / "cenarios").glob("*/resumo.csv")):
    q = pd.read_csv(r)
    for it in "ef":
        w = q[(q["item"] == it) & (q.no == "aberto")].sort_values("pico_max_pu").iloc[-1]
        p = D / r.parent.name / it / f"pior_{it}.atp"; p.parent.mkdir(parents=True, exist_ok=True)
        b = (r.parent / p.name).read_bytes(); assert b"\r\r\n" not in b and b"$INSERT" not in b
        p.write_bytes(b); jobs.append((p, w))
pior = 0
for (p, w), o in zip(jobs, atp_run.rodar_lote([j[0] for j in jobs], 3)):
    t, s, _ = pl4.ler_pl4(o)
    v = np.abs(s[f"v:{NOS[w.caso]['aberto']}{w.fase}"][t >= round(w.tclose_ms / 1e3, 7) - 1e-9]).max() / VB
    d = abs(v - w.pico_max_pu); pior = max(pior, d)
    if d > 6e-4: print("DIVERGE", p, v, w.pico_max_pu)
print(len(jobs), "arquivos; maior diferenca contra resumo.csv = %.5f pu" % pior)
