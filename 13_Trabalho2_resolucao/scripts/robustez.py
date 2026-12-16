"""Robustez de (e) e (f) e do radar (auditoria de 15/12/2026). Equivalentes principais, dois lados, 3 polos simultaneos.

  python robustez.py bergeron|ehs|fino|falta|dt     (cada parte grava o seu CSV em ../)
  bergeron -> robustez_bergeron.csv : LT em Bergeron (60 Hz) nos 19 cenarios + atual
  ehs      -> robustez_ehs.csv      : cabo de aco EAR seccionado (so o OPGW continuo): aproxima z0 das tabelas da EPE
  fino     -> robustez_fino.csv     : fechamento de 0,1 em 0,1 ms (167 instantes) em vez de 0,5 ms
  falta    -> robustez_falta.csv    : item (f) com a falta nas fases A, B, C e no meio/no inicio da LT (cabo Bluejay)
  dt       -> robustez_dt.csv       : dt = 1 us no cenario vencedor
Criterios como em consolidar_transitorios.py: (e) terminal aberto; (f) fases sas, terminal aberto ou barra da fonte.
"""
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

import atp_run
import lpne_lcc as L
import montar_t2 as m
import pl4
import seq_params
from carga_atp import linha_bergeron
from rodar_t2 import INSTANTES, VB, WORK, linha_do_cenario

BASE = WORK / "robustez"
FINO = [1 / 60 + 1e-4 * k for k in range(167)]


def lote(cen, linha, item, inst, fase="A", local="aberto", dt=2e-6):
    d = BASE / "run" / f"{cen}_{item}"
    jobs = []
    for k, t in enumerate(inst):
        p = m.montar(d / f"{k:03d}" / "c.atp", linha, t, t, falta=item == "f", tmax=0.1, dt=dt)
        if item == "f" and (fase, local) != ("A", "aberto"):
            n = {"aberto": ("AIABR", "BPABR"), "meio": ("AT072", "BT072"), "fonte": ("APLTX", "BILTX")}[local]
            s = p.read_bytes().decode("latin1")
            for a, b in (("AIABRA", n[0] + fase), ("BPABRA", n[1] + fase)):
                assert s.count(f"  {a}      ") == 1
                s = s.replace(f"  {a}      ", f"  {b}      ")
            p.write_bytes(s.encode("latin1"))
        jobs.append(p)
    out = []
    for p, t0 in zip(atp_run.rodar_lote(jobs, 3), inst):
        t, s, _ = pl4.ler_pl4(p)
        k = t >= t0 - 1e-9
        for lado, no, papel in (("Pocos", "AIABR", "aberto"), ("Pocos", "APOCS", "fonte"),
                                ("Itajuba", "BPABR", "aberto"), ("Itajuba", "BITAJ", "fonte")):
            for f in "ABC":
                if (item == "e" and papel == "fonte") or (item == "f" and f == fase):
                    continue
                out.append(dict(lado=lado, no=papel, fase=f, tclose_ms=t0 * 1e3, pico=np.abs(s[f"v:{no}{f}"][k]).max() / VB))
    shutil.rmtree(d)
    o = pd.DataFrame(out)
    return o.loc[o.pico.idxmax()]


def ehs_seccionado(cen):
    """LT com o cabo EAR (x > 0) sem corrente longitudinal (R = 99999 ohm/km); JMarti."""
    v = pd.read_csv(m.RAIZ / "validacao_lcc.csv").set_index("cenario").loc[cen]
    g = L.geometria(v.config, v.cabo.split("x")[1].strip(), v.R_sub_ohm_km)
    g = [replace(c, r="99999.") if (c.fase == 0 and c.x > 0) else c for c in g]
    L.WORK = BASE / "ehs"
    seq_params.PASTA = BASE / "ehs" / "seq"
    q = seq_params.seq(g, cen)
    return L.linha_lin(v.config, cen.split("_")[1], g), {f"{k}_desvio_pct": 100 * (q[k] / v[f"{k}_desafio2"] - 1)
                                                         for k in ("r0", "x0", "b0")}


def main(parte):
    T = pd.read_csv(m.RAIZ / "transitorios.csv")
    T = T[T["eq"] == "sem_linha_PRINCIPAL"].set_index("cenario")
    T = T[~T.index.str.contains("_2")]
    cand = [c for c in T.index if c != "atual"]
    rows = []
    if parte == "falta":
        for c in ("CST4_Bluejay", "CSH2_Bluejay", "CSH6_Bluejay", "CSH7_Bluejay"):
            for local, fase in (("aberto", "A"), ("aberto", "B"), ("aberto", "C"), ("meio", "A"), ("fonte", "A")):
                w = lote(c, linha_do_cenario(c), "f", INSTANTES, fase, local)
                rows.append(dict(cenario=c, local_falta=local, fase_falta=fase, f_pu=w.pico, lado=w.lado, no=w.no,
                                 fase=w.fase, tclose_ms=w.tclose_ms))
    else:
        for c in {"bergeron": cand + ["atual"], "dt": ["CSH6_Bluejay"]}.get(parte, cand):
            r, linha = dict(cenario=c), None
            if parte == "ehs":
                linha, q = ehs_seccionado(c)
                r.update(q)
            linha = linha or (linha_bergeron(c) if parte == "bergeron" else linha_do_cenario(c))
            for it in "ef":
                w = lote(c, linha, it, FINO if parte == "fino" else INSTANTES, dt=1e-6 if parte == "dt" else 2e-6)
                r.update({f"{it}_pu": w.pico, f"{it}_lado": w.lado, f"{it}_tclose_ms": w.tclose_ms,
                          f"{it}_dif_pu": w.pico - T.loc[c][f"{it}_pu"]})
            rows.append(r)
            print(r, flush=True)
    df = pd.DataFrame(rows).round(4)
    df.to_csv(m.RAIZ / f"robustez_{parte}.csv", index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
