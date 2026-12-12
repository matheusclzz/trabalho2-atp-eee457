"""Mede, no cenario vencedor (CSH6_Bluejay), a oscilacao pos-fechamento e a sobretensao temporaria de (f)
(VALIDACAO_T2.md, rodada 3, item a). Saida: ../oscilacao_vencedor.csv

Para o pior fechamento de (e) e de (f) (terminal aberto, pior lado):
  1. regime pos-manobra: caso ATP com o disjuntor fechado desde t = -1 s (e a falta, em f) -> v_ss(t);
     amplitude de 60 Hz por fase (fases sas em f) no terminal aberto e na barra da fonte;
  2. conferencia: amplitude de 60 Hz no fim da simulacao transitoria (150-200 ms, minimos quadrados
     constante + 60 Hz, como no T1);
  3. oscilacao: x(t) = v(t) - v_ss(t) depois do fechamento; frequencia dominante pela FFT (janela de Hann,
     zero-padding) e amortecimento pelo ajuste de A exp(-t/tau) cos(2 pi f t + phi) (scipy curve_fit).
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

import atp_run
import montar_t2 as m
import pl4
from rodar_t2 import NOS, VB, WORK, linha_do_cenario

CEN = "CSH6_Bluejay"
RAIZ = m.RAIZ


def amp60(t, v, t0, t1):
    k = (t >= t0) & (t <= t1)
    w = 2 * np.pi * 60
    M = np.column_stack([np.ones(k.sum()), np.cos(w * t[k]), np.sin(w * t[k])])
    c, *_ = np.linalg.lstsq(M, v[k], rcond=None)
    return np.hypot(c[1], c[2])


def main():
    res = pd.read_csv(RAIZ / "cenarios" / CEN / "resumo.csv")
    linha = linha_do_cenario(CEN)
    rows = []
    for item, falta in (("e", False), ("f", True)):
        w = res[(res["item"] == item) & (res.no == "aberto")].sort_values("pico_max_pu").iloc[-1]
        k, caso, tc = int(w.k), w.caso, w.tclose_ms / 1e3
        t, s, _ = pl4.ler_pl4(WORK / "runs" / CEN / f"{item}_{k:02d}" / f"{item}_{k:02d}.pl4")
        ss_atp = m.montar(WORK / "osc" / f"ss_{item}.atp", linha, -1.0, -1.0, falta=falta, tmax=float(t[-1]) + 1e-6)
        ts, ss, _ = pl4.ler_pl4(atp_run.rodar(ss_atp))
        n = NOS[caso]
        for papel in ("aberto", "fonte"):
            for f in ("B", "C") if falta else ("A", "B", "C"):
                nome = f"v:{n[papel]}{f}"
                v, vs = s[nome], np.interp(t, ts, ss[nome])
                r = dict(cenario=CEN, item=item, caso=caso, lado=n["lado"], no=papel, fase=f, tclose_ms=tc * 1e3,
                         pico_pu=np.abs(v[t >= tc]).max() / VB,
                         regime_60Hz_pu=amp60(ts, ss[nome], ts[-1] - 0.05, ts[-1]) / VB,
                         fim_transitorio_60Hz_pu=amp60(t, v, t[-1] - 0.05, t[-1]) / VB)
                # oscilacao residual
                kk = t >= tc + 0.002
                x, tt = (v - vs)[kk] / VB, t[kk] - tc
                dt = tt[1] - tt[0]
                nfft = 1 << 18
                X = np.abs(np.fft.rfft(x * np.hanning(len(x)), nfft))
                fr = np.fft.rfftfreq(nfft, dt)
                band = (fr > 20) & (fr < 2000)
                f0 = fr[band][np.argmax(X[band])]
                mod = lambda tt_, A, tau, ff, ph, c: A * np.exp(-tt_ / tau) * np.cos(2 * np.pi * ff * tt_ + ph) + c
                try:
                    p, _ = curve_fit(mod, tt, x, p0=[np.abs(x).max(), 0.08, f0, 0, 0], maxfev=20000,
                                     bounds=([0, 1e-3, 0.5 * f0, -10, -5], [10, 10, 1.5 * f0, 10, 5]))
                    tau, ffit = p[1], p[2]
                except RuntimeError:
                    tau, ffit = np.nan, np.nan
                r.update(f_dominante_FFT_Hz=f0, f_ajuste_Hz=ffit, tau_ajuste_ms=tau * 1e3,
                         residuo_rms_pu=np.sqrt(np.mean(x ** 2)))
                rows.append(r)
    df = pd.DataFrame(rows)
    df.round(4).to_csv(RAIZ / "oscilacao_vencedor.csv", index=False)
    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
