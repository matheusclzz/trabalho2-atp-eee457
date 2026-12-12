"""Criterios de regime (a)-(d) + SIL de todos os cenarios -> ../criterios_regime.csv (DECISOES.md D2, D5).

Carga fixa para todos (D2): P = 921 MW (SIL da linha atual), fp = 0,92 indutivo (DEFAULTS de lt138kv_polygon7.py);
sensibilidade com fp = 1. V = 500 kV, l = 140 km.
  (a) ampacidade: Normal [A] do Desafio2 e MVA = sqrt(3)*500*I
  (b) perfil: dV% = I (R cos phi + X sin phi) / (V/sqrt3) * 100 (cinco_criterios.md), R = r1 l, X = x1 l;
      complementares: regulacao pelo quadripolo exato (|Vs|/|A| - |Vr|)/|Vr| com Vr = 1 pu na carga, e 1/|A|
  (c) perdas: 3 I^2 r1 l (MW e % de P); complementar: Ps - Pr pelo quadripolo exato
  (d) P max = V^2/(x1 l) (cinco_criterios.md). (A variante "com os equivalentes em serie" foi retirada na revisao
      do chat, VALIDACAO_T2 rodada 2: somar as duas impedancias de curto-circuito ignora os caminhos pela rede e
      nao representa o limite de transmissao.)
Linha atual: parametros do stb-65.pdf (os mesmos da SIL de 920,5 MW); ampacidade = 3 x (Normal do Desafio2 4xRail / 4),
  so como referencia (nao entra na normalizacao).
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
V, L, P = 500e3, 140.0, 921e6


def quadripolo(z, y):
    g, zc = np.sqrt(z * y), np.sqrt(z / y)
    return np.cosh(g * L), zc * np.sinh(g * L), np.sinh(g * L) / zc


def criterios(r1, x1, b1, inormal, fp):
    z, y = r1 + 1j * x1, 1j * b1 * 1e-6
    I = P / (np.sqrt(3) * V * fp)
    sen = np.sqrt(1 - fp ** 2)
    dv = I * (r1 * L * fp + x1 * L * sen) / (V / np.sqrt(3)) * 100
    perdas = 3 * I ** 2 * r1 * L / 1e6
    A, B, C = quadripolo(z, y)
    Vr = V / np.sqrt(3)
    Ir = I * (fp - 1j * sen)                                  # carga indutiva
    Vs, Is = A * Vr + B * Ir, C * Vr + A * Ir
    reg = (abs(Vs) / abs(A) - abs(Vr)) / abs(Vr) * 100
    perdas_q = 3 * ((Vs * np.conj(Is)).real - (Vr * np.conj(Ir)).real) / 1e6
    return dict(I_carga_A=I, a_ampacidade_A=inormal, a_ampacidade_MVA=np.sqrt(3) * 500 * inormal / 1e3,
                b_dV_pct=dv, b_regulacao_quadripolo_pct=reg, Vs_pu_quadripolo=abs(Vs) / Vr, ferranti_1_sobre_A=abs(1 / A),
                c_perdas_MW=perdas, c_perdas_pct=100 * perdas / (P / 1e6), c_perdas_quadripolo_MW=perdas_q,
                d_Pmax_MW=V ** 2 / (x1 * L) / 1e6)


def main():
    v = pd.read_csv(RAIZ / "validacao_lcc.csv")
    sil = pd.read_csv(RAIZ / "sil_cenarios.csv")
    base = [dict(cenario="atual", config="STB65 atual", cabo="3 x Rail", r1=0.01964, x1=0.34107, b1=4.62429,
                 inormal=3 * 3190 / 4)]
    for _, r in v.iterrows():
        cab = sil[(sil.config == "500" + r.config) & (sil.cabo == r.cabo)].iloc[0]
        base.append(dict(cenario=r.cenario, config=r.config, cabo=r.cabo, r1=r.r1_desafio2, x1=r.x1_desafio2,
                         b1=r.b1_desafio2, inormal=cab.Inormal_A))
    rows = []
    for b in base:
        zc = np.sqrt(b["x1"] / (b["b1"] * 1e-6))
        row = dict(cenario=b["cenario"], config=b["config"], cabo=b["cabo"], candidato=b["cenario"] != "atual",
                   r1=b["r1"], x1=b["x1"], b1=b["b1"], Zc_ohm=zc, SIL_MW=(V / 1e3) ** 2 / zc)
        row.update(criterios(b["r1"], b["x1"], b["b1"], b["inormal"], 0.92))
        s1 = criterios(b["r1"], b["x1"], b["b1"], b["inormal"], 1.0)
        row.update(b_dV_pct_fp1=s1["b_dV_pct"], c_perdas_MW_fp1=s1["c_perdas_MW"])
        rows.append(row)
    df = pd.DataFrame(rows)
    df.round(5).to_csv(RAIZ / "criterios_regime.csv", index=False)
    cols = ["cenario", "SIL_MW", "a_ampacidade_A", "b_dV_pct", "b_regulacao_quadripolo_pct", "c_perdas_MW",
            "c_perdas_quadripolo_MW", "d_Pmax_MW", "ferranti_1_sobre_A"]
    print(df[cols].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
