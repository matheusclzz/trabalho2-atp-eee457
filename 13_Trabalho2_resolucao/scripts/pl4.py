"""Leitor de arquivos .pl4 do ATP (formato PISA / "C-like", NOPISA = 0).

Layout observado (tpbigm MinGW 2024):
  bytes 36..39  float32  Tmax
  bytes 40..43  float32  deltaT
  bytes 48..51  int32    2 * numero de variaveis
  bytes 80..    16 bytes por variavel: 3 espacos, tipo (1 char), FROM (6), TO (6)
                tipo 4 = tensao de no; 7 = corrente de ramo (codigos usuais do ATP)
  final         float32 em linhas de (1 + nvar) valores: t, var1, var2, ...

Uso:
  from pl4 import ler_pl4
  t, sinais, info = ler_pl4("caso.pl4")   # sinais["v:JAABRA"] -> np.ndarray
"""
from __future__ import annotations

import struct
from pathlib import Path

import numpy as np

TIPOS = {"4": "v", "7": "c", "8": "v", "9": "c"}


def ler_pl4(caminho: str | Path):
    dados = Path(caminho).read_bytes()
    tmax = struct.unpack_from("<f", dados, 36)[0]
    dt = struct.unpack_from("<f", dados, 40)[0]
    nvar = struct.unpack_from("<i", dados, 48)[0] // 2

    nomes = []
    for i in range(nvar):
        reg = dados[80 + 16 * i: 96 + 16 * i].decode("latin1")
        tipo, de, para = reg[3], reg[4:10].strip(), reg[10:16].strip()
        prefixo = TIPOS.get(tipo, "x" + tipo)
        nome = f"{prefixo}:{de}" + (f"-{para}" if para else "")
        while nome in nomes:  # nomes repetidos (raro)
            nome += "'"
        nomes.append(nome)

    largura = (nvar + 1) * 4
    inicio_min = 80 + 16 * nvar
    nlin = (len(dados) - inicio_min) // largura
    inicio = len(dados) - nlin * largura
    m = np.frombuffer(dados, dtype="<f4", count=nlin * (nvar + 1), offset=inicio)
    m = m.reshape(nlin, nvar + 1).astype(float)
    t = m[:, 0]
    if abs(t[0]) > 1e-9 or np.any(np.diff(t) <= 0):
        raise ValueError(f"{caminho}: eixo de tempo inconsistente; layout do .pl4 diferente do esperado")
    sinais = {n: m[:, k + 1] for k, n in enumerate(nomes)}
    info = {"dt": dt, "tmax": tmax, "nvar": nvar, "npontos": nlin, "offset_dados": inicio}
    return t, sinais, info


if __name__ == "__main__":
    import sys

    t, s, info = ler_pl4(sys.argv[1])
    print(info)
    for n, v in s.items():
        print(f"{n:16s} max {v.max():14.4f}  min {v.min():14.4f}")
