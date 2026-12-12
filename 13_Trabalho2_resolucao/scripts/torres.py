"""Geometrias das torres (EPE-DEE-NT-012/2018-rev1), no mesmo criterio do LCC da Ana para a 500CST3:
  - para-raios na altura da estrutura (media da faixa da EPE);
  - fases abaixo dos para-raios pelas cotas da figura;
  - altura no meio do vao = altura na torre - flecha normal (media da faixa); para-raios: 80 % da flecha
    (a Ana usou 15,64 m = 0,8 x 19,55 m).
Para-raios: mesmos cabos do LCC da Ana (esquerdo 0,698 ohm/km d = 1,33 cm; direito 4,1889 ohm/km d = 0,914 cm).

Cabos de fase:
  Gannet (CAA 26/7): T/D .3156, R .0964257 ohm/km, d 2,576 cm   (como a Ana)
  Rail   (CAA 45/7): d 2,959 cm, T/D = (29,59 - 7,4)/(2 x 29,59) = .375 (condutores-caa.csv do professor);
  R = 0,060 x [1 + 0,00403 (50 - 20)] = 0,0673 ohm/km: mesma regra que da o 0,0964 do Gannet no STB-65 do professor
"""
from __future__ import annotations

from lcc_jmarti import Condutor, deslocar, torre_E3

RAIL = dict(td=".375", r=".0673", ix=4, diam=2.959)  # Rcc20 0,060 (condutores-caa.csv do professor) x 1,1212 (50 C, mesma regra do Gannet no STB-65)
PR_ESQ = dict(td=".5", r=".698", ix=4, diam=1.33)
PR_DIR = dict(td=".5", r="4.1889", ix=4, diam=0.914)


def _feixe(fase, xc, ht, hm, pts, cabo):
    return [Condutor(fase, x=round(xc + dx, 4), h_torre=round(ht + dy, 4), h_meio=round(hm + dy, 4), **cabo)
            for dx, dy in pts]


def _quadrado(s):
    h = s / 2
    return [(h, h), (-h, h), (-h, -h), (h, -h)]


def cdv4() -> list[Condutor]:
    """500CDV4 circuito duplo, 4xRail (feixe quadrado s = 1,1 m). Fig. 4-17.
    Posicoes 1-3: circuito esquerdo (cima, meio, baixo); 4-6: circuito direito (cima, meio, baixo).
    Arranjo da EPE: esquerdo A/B/C (cima->baixo), direito C/B/A."""
    topo, flecha = 68.25, 23.25
    pr_meio = topo - 0.8 * flecha
    niveis = [(topo - 9.2, 7.6), (topo - 20.2, 7.9), (topo - 31.2, 8.7)]
    c = []
    for k, (h, x) in enumerate(niveis):
        c += _feixe(1 + k, -x, h, h - flecha, _quadrado(1.1), RAIL)
    for k, (h, x) in enumerate(niveis):
        c += _feixe(4 + k, x, h, h - flecha, _quadrado(1.1), RAIL)
    c.append(Condutor(0, x=-10.0, h_torre=topo, h_meio=round(pr_meio, 4), **PR_ESQ))
    c.append(Condutor(0, x=10.0, h_torre=topo, h_meio=round(pr_meio, 4), **PR_DIR))
    return c


def csh7() -> list[Condutor]:
    """500CSH7 circuito simples, 6xRail, fases horizontais (x = -6,5 / 0 / +6,5). Fig. 4-21."""
    topo, flecha = 45.8, 22.6
    h = topo - 9.0
    lateral = [(1.05, 0), (-1.05, 0), (0.525, 1.3), (-0.525, 1.3), (0.525, -1.3), (-0.525, -1.3)]
    central = [(0.48, 0), (-0.48, 0), (0.24, 0.695), (-0.24, 0.695), (0.24, -0.695), (-0.24, -0.695)]
    c = _feixe(1, -6.5, h, h - flecha, lateral, RAIL) + _feixe(2, 0.0, h, h - flecha, central, RAIL) \
        + _feixe(3, 6.5, h, h - flecha, lateral, RAIL)
    c.append(Condutor(0, x=-15.0, h_torre=topo, h_meio=round(topo - 0.8 * flecha, 4), **PR_ESQ))
    c.append(Condutor(0, x=15.0, h_torre=topo, h_meio=round(topo - 0.8 * flecha, 4), **PR_DIR))
    return c


def corredor(torre) -> list[Condutor]:
    """Duas torres de circuito simples com eixos em x = -20 m (circ. 1) e +20 m (circ. 2)."""
    t = torre()
    c = deslocar(t, -20.0, 0) + deslocar(t, 20.0, 3)
    return [x for x in c if x.fase] + [x for x in c if not x.fase]


def ordenar(c):
    return [x for x in c if x.fase] + [x for x in c if not x.fase]


TORRES_SIMPLES = {"E3": torre_E3, "CSH7": csh7}


def csh7_nb() -> list[Condutor]:
    """500CSH7 com feixes representados como hexagonos regulares (campos NB do ATP), com o mesmo raio
    equivalente (GMR capacitivo) dos feixes reais da Fig. 4-21: lateral 1,2751 m, central 0,6406 m.
    Usado porque, com os 36 subcondutores explicitos, o JMarti do corredor 2xCSH7 da resultado espurio
    (ver RESULTADOS.md)."""
    topo, flecha = 45.8, 22.6
    h = topo - 9.0
    c = []
    for fase, x, lado in ((1, -6.5, 1.2751), (2, 0.0, 0.6406), (3, 6.5, 1.2751)):
        c.append(Condutor(fase, x=x, h_torre=h, h_meio=round(h - flecha, 4), separ_cm=round(lado * 100, 2),
                          alpha=0.0, nb=6, **RAIL))
    c.append(Condutor(0, x=-15.0, h_torre=topo, h_meio=round(topo - 0.8 * flecha, 4), **PR_ESQ))
    c.append(Condutor(0, x=15.0, h_torre=topo, h_meio=round(topo - 0.8 * flecha, 4), **PR_DIR))
    return c
