"""Sensibilidade dos transitorios (e), (f) ao modelo de linha: JMarti (principal) x Bergeron (parametros constantes
a 60 Hz). Motivo: o ajuste JMarti nao reproduz as perdas de 60 Hz (carga_atp.csv), e a oscilacao pos-fechamento de
~138 Hz e pouco amortecida. Mesma varredura do rodar_t2 (34 fechamentos, 2 lados, equivalentes principais).
Saida: ../sens_bergeron.csv
"""
import pandas as pd

import atp_run
import montar_t2 as m
from carga_atp import linha_bergeron
from rodar_t2 import INSTANTES, TMAX, WORK, picos

CENS = ["CST4_Bluejay", "CSH6_Bluejay", "CSH7_Bluejay"]


def main():
    rows = []
    for cen in CENS:
        linha = linha_bergeron(cen)
        jobs = []
        for item, falta in (("e", False), ("f", True)):
            for k, tc in enumerate(INSTANTES):
                a = m.montar(WORK / "runs_berg" / cen / f"{item}_{k:02d}" / f"{item}_{k:02d}.atp", linha, tc, tc,
                             falta=falta, tmax=TMAX)
                jobs.append((item, tc, a))
        pl4s = atp_run.rodar_lote([j[2] for j in jobs], paralelos=6)
        d = pd.DataFrame([dict(item=i, **r) for (i, tc, _), p in zip(jobs, pl4s) for r in picos(p, tc)])
        e = d[(d["item"] == "e") & (d.no == "aberto")].pico_pu.max()
        f = d[(d["item"] == "f") & (d.fase != "A")].pico_pu.max()
        tr = pd.read_csv(m.RAIZ / "transitorios.csv")
        j = tr[(tr.cenario == cen) & (tr["eq"] == "sem_linha_PRINCIPAL")].iloc[0]
        rows.append(dict(cenario=cen, e_jmarti_pu=j.e_pu, e_bergeron_pu=e, f_jmarti_pu=j.f_pu, f_bergeron_pu=f))
        print(rows[-1])
    df = pd.DataFrame(rows)
    df["dif_e_pu"] = df.e_bergeron_pu - df.e_jmarti_pu
    df["dif_f_pu"] = df.f_bergeron_pu - df.f_jmarti_pu
    df.round(4).to_csv(m.RAIZ / "sens_bergeron.csv", index=False)
    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
