"""Valida o montador do T2 (montar_t2.py) contra o ATPDraw do professor: monta com ele o exemplo da pasta 10
(LT Sao Simao-Jaguara, equivalentes da Tabela 1 do PDF, fechamento em 16,6667 ms) e compara com os picos que o
professor obteve no ATPDraw (Tabela 5 do PDF). Saida: ../validacao_montador_ssj.csv

A LT 325-370 e lida do mesmo .atp da rede (blocos 'C 325 -> 370'), que vai de Jaguara (B0325) a S. Simao (B0370).
No montador, o caso A energiza o no inicial do bloco: aqui, A = energiza por Jaguara (caso B do professor) e
B = energiza por S. Simao (caso A do professor).
"""
import re

import numpy as np
import pandas as pd

import atp_run
import montar_t2 as m
import pl4
from rodar_t2 import VB, WORK

W = 2 * np.pi * 60
# Tabela 1 do PDF do professor (R em ohm, L em mH)
EQ = {"Jaguara": (1.9128, 161.161, 5.0003, 159.212), "SSimao": (0.8436, 82.1348, 1.3976, 69.9342)}
PROF = {"A": ("Jaguara", "Sao Simao", (1.77, 1.58, 1.52), (2.57, 1.93, 2.16)),
        "B": ("Sao Simao", "Jaguara", (1.31, 1.43, 1.40), (2.26, 2.20, 2.16))}


def bloco_ssj():
    L = m.ATP_REDE.read_text("latin1").splitlines()
    ini = next(i for i, l in enumerate(L) if l.startswith("C 325 -> 370,"))
    fim = next(i for i in range(ini, len(L)) if re.match(r"^C \d+ -> \d+,", L[i]) and "325 -> 370" not in L[i])
    return "\n".join(L[ini:fim])


def main():
    def eqd(nome):
        r1, l1, r0, l0 = EQ[nome]
        return {"R1_ohm": r1, "X1_ohm": l1 * W / 1e3, "R0_ohm": r0, "X0_ohm": l0 * W / 1e3}
    m.equivalentes = lambda caso=None: {102: eqd("Jaguara"), 1503: eqd("SSimao")}
    m.MAPA_A = {"B0325": "APLTX", "T0201": "AT071", "T0202": "AT072", "T0203": "AT073", "B0370": "AIABR"}
    m.MAPA_B = {"B0325": "BPABR", "T0201": "BT071", "T0202": "BT072", "T0203": "BT073", "B0370": "BILTX"}
    atp = m.montar(WORK / "valid_ssj" / "ssj.atp", bloco_ssj(), 1 / 60, 1 / 60, tmax=0.06)
    t, s, _ = pl4.ler_pl4(atp_run.rodar(atp))
    k = t >= 1 / 60 - 1e-9
    rows = []
    for caso, (fonte_no, aberto_no) in {"A": ("APOCS", "AIABR"), "B": ("BITAJ", "BPABR")}.items():
        lado, aberto, pf, pa = PROF[caso]
        for papel, no, ref in (("fonte", fonte_no, pf), ("aberto", aberto_no, pa)):
            for i, f in enumerate("ABC"):
                v = np.abs(s[f"v:{no}{f}"][k]).max() / VB
                rows.append(dict(energiza_por=lado, no=papel, fase=f, montador_pu=round(v, 3), professor_pu=ref[i],
                                 dif_pu=round(v - ref[i], 3)))
    df = pd.DataFrame(rows)
    df.to_csv(m.RAIZ / "validacao_montador_ssj.csv", index=False)
    print(df.to_string(index=False))
    print("max |dif| = %.3f pu" % df.dif_pu.abs().max())


if __name__ == "__main__":
    main()
