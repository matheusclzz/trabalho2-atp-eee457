"""Varredura de energizacao do T2 para um cenario (itens e, f), pelos dois terminais.

  python rodar_t2.py atual [--eq sem_linha_PRINCIPAL|com_linha_CSV]

Para cada instante de fechamento (3 polos simultaneos, 16,667 a 33,167 ms, passo 0,5 ms):
  (e) sem falta; (f) fase A em curto franco no terminal aberto desde t = -1 s.
Casos A (fecha em Pocos, Itajuba aberto) e B (fecha em Itajuba, Pocos aberto) no mesmo .atp.
Saidas em ../<cenario>[_csv]/: varredura.csv (picos por instante, no, fase), resumo.csv, .atp/.lis do pior caso,
figuras das formas de onda do pior caso.
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

import atp_run
import montar_t2 as m
import pl4

VB = 408248.29
INSTANTES = [round(1 / 60 + 0.0005 * k, 7) for k in range(34)]
TMAX = 0.2
WORK = Path(r"C:/ATP/work/T2")
NOS = {"A": {"fonte": "APOCS", "aberto": "AIABR", "lado": "Pocos"},
       "B": {"fonte": "BITAJ", "aberto": "BPABR", "lado": "Itajuba"}}


def linha_do_cenario(cen: str) -> str:
    if cen == "atual":
        return m.bloco_linha_atual()
    p = WORK / "lcc" / f"{cen}.lin"          # blocos JMarti gerados para os cenarios LPNE
    return p.read_text("latin1")


def picos(pl4file, tcl):
    t, s, _ = pl4.ler_pl4(pl4file)
    k = t >= tcl - 1e-9
    out = []
    for caso, n in NOS.items():
        for papel in ("fonte", "aberto"):
            for f in "ABC":
                v = s[f"v:{n[papel]}{f}"]
                out.append(dict(caso=caso, lado=n["lado"], no=papel, fase=f, pico_pu=np.abs(v[k]).max() / VB))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cenario")
    ap.add_argument("--eq", default="sem_linha_PRINCIPAL")
    a = ap.parse_args()
    tag = a.cenario + ("" if a.eq == "sem_linha_PRINCIPAL" else "_csv")
    pasta = WORK / "runs" / tag
    linha = linha_do_cenario(a.cenario)
    jobs = []
    for item, falta in (("e", False), ("f", True)):
        for k, tc in enumerate(INSTANTES):
            nome = pasta / f"{item}_{k:02d}" / f"{item}_{k:02d}.atp"
            m.montar(nome, linha, tc, tc, falta=falta, tmax=TMAX, eq_caso=a.eq)
            jobs.append((item, k, tc, nome))
    pl4s = atp_run.rodar_lote([j[3] for j in jobs], paralelos=6)
    rows = []
    for (item, k, tc, _), p in zip(jobs, pl4s):
        for r in picos(p, tc):
            rows.append(dict(cenario=a.cenario, eq=a.eq, item=item, k=k, tclose_ms=tc * 1e3, **r))
    df = pd.DataFrame(rows)
    saida = m.RAIZ / "cenarios" / tag
    saida.mkdir(parents=True, exist_ok=True)
    df.round(5).to_csv(saida / "varredura.csv", index=False)

    # resumo: (e) pico maximo no terminal aberto; (f) pico maximo nas fases sas (B, C), aberto e fonte
    res = []
    for item in ("e", "f"):
        for caso in "AB":
            d = df[(df.item == item) & (df.caso == caso)]
            if item == "f":
                d = d[d.fase != "A"]
            for no in ("aberto", "fonte"):
                dn = d[d.no == no]
                w = dn.loc[dn.pico_pu.idxmax()]
                res.append(dict(cenario=a.cenario, eq=a.eq, item=item, caso=caso, lado=NOS[caso]["lado"], no=no,
                                pico_max_pu=w.pico_pu, fase=w.fase, tclose_ms=w.tclose_ms, k=int(w.k),
                                pico_medio_pu=dn.groupby("k").pico_pu.max().mean()))
    rs = pd.DataFrame(res)
    rs.round(4).to_csv(saida / "resumo.csv", index=False)
    print(rs.round(3).to_string(index=False))
    # guarda .atp/.lis do pior caso de cada item (terminal aberto, pior lado)
    for item in ("e", "f"):
        w = rs[(rs.item == item) & (rs.no == "aberto")].sort_values("pico_max_pu").iloc[-1]
        src = pasta / f"{item}_{int(w.k):02d}"
        for ext in (".atp", ".lis"):
            shutil.copy(src / f"{item}_{int(w.k):02d}{ext}", saida / f"pior_{item}{ext}")
        figura(src / f"{item}_{int(w.k):02d}.pl4", w.tclose_ms / 1e3, saida / f"pior_{item}.png",
               f"{a.cenario} ({a.eq}) item ({item}): pior fechamento t = {w.tclose_ms:.2f} ms")


def figura(pl4file, tcl, png, titulo):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t, s, _ = pl4.ler_pl4(pl4file)
    fig, ax = plt.subplots(2, 2, figsize=(11, 6), sharex=True, sharey=True)
    for i, (caso, n) in enumerate(NOS.items()):
        for j, papel in enumerate(("fonte", "aberto")):
            for f, c in zip("ABC", ("tab:red", "tab:green", "tab:blue")):
                ax[j, i].plot(t * 1e3, s[f"v:{n[papel]}{f}"] / VB, c, lw=0.8, label=f"fase {f}")
            ax[j, i].axvline(tcl * 1e3, ls="--", c="k", lw=0.6)
            ax[j, i].set_title(f"Caso {caso} (fecha em {n['lado']}): {papel} {n[papel]}", fontsize=9)
            ax[j, i].grid(alpha=0.3)
    ax[0, 0].legend(fontsize=7)
    for a_ in ax[1]:
        a_.set_xlabel("t (ms)")
    for a_ in ax[:, 0]:
        a_.set_ylabel("V (pu)")
    fig.suptitle(titulo, fontsize=10)
    fig.tight_layout()
    fig.savefig(png, dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
