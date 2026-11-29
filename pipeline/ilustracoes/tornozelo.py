"""Capa 3D: tornozelo e pé em vista anterolateral 3/4, com o complexo ligamentar lateral
(ligamento talofibular anterior em verde-água, com fibras rompidas) em destaque.
Camadas: tíbia (maléolo medial), fíbula (maléolo lateral), tálus (cúpula com cartilagem),
calcâneo (tuberosidade, seio do tarso), navicular, cuboide, cuneiformes, metatarsos (base
do 5º com tuberosidade), falanges; cápsula articular translúcida; ligamentos talofibular
anterior (alvo) e posterior, calcaneofibular, tibiofibular anterior inferior, bifurcado;
tendões fibular longo e curto atrás do maléolo até o cuboide e a base do 5º metatarso,
retináculo fibular; extensores longos e tibial anterior com retináculo inferior;
tendão de Aquiles e ventres do sóleo/fibulares esmaecendo para cima.
Tema: entorse lateral de tornozelo, recidiva e instabilidade crônica."""
import math
from ilustracoes._base import frame
from ilustracoes._malha3d import (Cena, render, FILTROS_3D, OSSO, CORTICAL, TEAL, TEAL_ESC, MUSCULO, MUSCULO_ESC, TENDAO,
                                  LIGAMENTO, NUCLEO, Mat, add, mul, norm, sub, lerp3)

TEAL_L = Mat("#10514A", "#45AC9E", "#D2F8F2", spec=.85, exp=52, borda="#E2FFFA", fibra="#EFFFFC", sss=.2)
CARTILAGEM = Mat("#5E8C86", "#BFE6E0", "#F4FFFD", spec=.9, exp=60, sss=.35)
CAPSULA = Mat("#62736F", "#CFDCD8", "#FFFFFF", spec=.8, exp=50, op=.26, sss=.4)
TEND = Mat("#6F7B7A", "#D6DFDD", "#FFFFFF", spec=.85, exp=56, fibra="#FFFFFF", sss=.25)
RETIN = Mat("#6E7F7B", "#D3DEDB", "#FFFFFF", spec=.6, exp=40, fibra="#FFFFFF", op=.72)

def ossos(sc):
    sc.vies = -10
    # tíbia (medial, atrás no quadro) e maléolo medial
    sc.tubo([(-2, 190, -10), (-2, 110, -10), (-1, 40, -10), (0, 14, -10)], [13, 11, 12, 16], OSSO, n=30)
    sc.elipsoide((2, 2, -22), (8, 11, 5), CORTICAL, n=22, m=12)
    # fíbula (lateral, voltada para a câmera): diáfise fina e maléolo lateral mais baixo e posterior
    sc.tubo([(-6, 190, 10), (-5, 110, 12), (-4, 40, 14), (-3, 10, 16)], [5.5, 4.4, 4.8, 7], OSSO, n=22)
    sc.elipsoide((-3, -6, 17), (8.5, 15, 7), CORTICAL, n=26, m=14)
    # tálus: corpo, cúpula com cartilagem, colo e cabeça
    sc.elipsoide((0, 0, 0), (16, 10, 13), CORTICAL, n=28, m=14)
    sc.vies = -9
    sc.elipsoide((0, 6, 0), (13, 5, 11), CARTILAGEM, n=26, m=12)
    sc.vies = -10
    sc.tubo([(10, -2, 2), (20, -6, 1), (27, -8, 0)], [8, 7, 8.5], CORTICAL, n=22)
    # calcâneo: corpo longo, tuberosidade posterior, processo anterior; seio do tarso
    def calc(p, th, ph):
        x, y, z = p
        y += 4 * math.exp(-((x + 18) / 7) ** 2) * (y > 0)                  # tuberosidade
        y -= 4 * math.exp(-((x - 6) / 6) ** 2) * (y > 0)                   # seio do tarso
        return (x, y, z * (1 - .12 * (x > 14)))
    sc.elipsoide((-6, -20, 3), (30, 12, 12), OSSO, n=34, m=16, deform=calc)
    # navicular, cuboide, cuneiformes
    sc.elipsoide((34, -8, -4), (6, 9, 10), OSSO, n=22, m=10)
    sc.elipsoide((30, -20, 11), (9, 8, 7), OSSO, n=22, m=10)
    for z in (-10, -3, 4):
        sc.elipsoide((44, -10 - (z + 10) * .35, z), (7, 7, 4), OSSO, n=18, m=8)
    # metatarsos e falanges (5º com tuberosidade na base)
    for k, z in enumerate((-12, -5, 1.5, 7.5, 13)):
        a = (50 + (k == 4) * -10, -14 - k * 1.4, z * .9)
        b = (76 - k * 2, -24 - k * .8, z)
        c = (100 - k * 5, -31 - k * .5, z * 1.05)
        sc.tubo([a, b, c], [4.8 - k * .3, 3.0 - k * .15, 3.8 - k * .2], OSSO, n=16)
        sc.elipsoide(c, (5 - k * .3, 4.6 - k * .3, 4.6 - k * .3), CORTICAL, n=14, m=8)
        d = (113 - k * 7, -33 - k * .3, z * 1.05); e = (123 - k * 9, -34, z * 1.05)
        sc.tubo([c, d, e], [3.1 - k * .2, 2.6 - k * .2, 2.4 - k * .2], CORTICAL, n=12)
    sc.elipsoide((40, -22, 16), (6, 5, 5), CORTICAL, n=16, m=8)            # tuberosidade do 5º metatarso

def moles_profundos(sc):
    sc.vies = -6
    # sóleo e ventres fibulares (esmaecem para cima, saem do quadro)
    sc.tubo([(-26, 200, 0), (-28, 140, 0), (-24, 80, 1), (-20, 50, 1)], [(12, 14), (15, 17), (9, 11), (3, 4)], MUSCULO_ESC, n=28, fibras=2, fibra_op=.26)
    sc.tubo([(-12, 200, 18), (-12, 140, 20), (-11, 80, 20), (-10, 46, 20)], [7, 8.5, 6.5, 3], MUSCULO, n=24, fibras=2, fibra_op=.3)
    # tibial anterior e extensores (ventres na frente da perna, saem pelo topo)
    sc.tubo([(16, 220, -8), (18, 160, -8), (18, 110, -8), (17, 80, -9)], [(8, 9), (9, 10), (6, 7), (2.5, 3)], MUSCULO, n=24, fibras=2, fibra_op=.3)
    sc.tubo([(10, 220, 6), (11, 160, 6), (12, 110, 6), (13, 74, 5)], [(6, 7), (7, 8), (5, 6), (2.2, 2.6)], MUSCULO_ESC, n=24, fibras=2, fibra_op=.28)
    # tendão de Aquiles até a tuberosidade do calcâneo
    sc.tubo([(-24, 90, 1), (-26, 50, 1), (-28, 20, 2), (-30, -2, 2), (-34, -14, 2)], [(6, 3.2), (5, 3.4), (4.6, 3.6), (5, 3.8), (6, 4)],
            TENDAO, n=20, fibras=2, fibra_op=.45)
    # cápsula articular translúcida (envolve tálus e maléolos)
    sc.vies = -1
    sc.elipsoide((2, 2, 0), (22, 15, 24), CAPSULA, n=26, m=14)

def ligamentos(sc):
    sc.vies = 2
    def faixa(o0, o1, i0, i1, nrm, mat, v0=0.0, v1=1.0, u0=0.0, u1=1.0, bojo=1.4, nu=14, nv=6):
        """Ligamento como lâmina: borda de origem (o0-o1) até a de inserção (i0-i1), abaulada para fora."""
        def f(u, v):
            uu = u0 + (u1 - u0) * u; vv = v0 + (v1 - v0) * v
            o = lerp3(o0, o1, vv); i = lerp3(i0, i1, vv)
            cintura = 1 - .18 * math.sin(math.pi * uu)                 # mais estreito no meio, alarga nas inserções
            p = lerp3(o, i, uu)
            c = lerp3(lerp3(o0, o1, .5), lerp3(i0, i1, .5), uu)
            p = add(c, mul(sub(p, c), cintura))
            return add(p, mul(nrm, bojo * math.sin(math.pi * uu) * (1 - .5 * abs(vv - .5))))
        sc.folha(f, mat, nu=nu, nv=nv, esp=1.0, fibras=1, fibra_op=.45)
    # tibiofibular anterior inferior (oblíquo, acima do tálus)
    sc.vies = 2
    faixa((4, 26, -6), (8, 18, -8), (0, 12, 15), (2, 4, 16), norm((.8, .1, .5)), LIGAMENTO)
    # talofibular posterior (atrás)
    sc.vies = -3
    faixa((-9, -4, 15), (-9, -11, 15), (-16, -3, 0), (-16, -9, 0), norm((-.6, 0, .6)), LIGAMENTO)
    # ligamento bifurcado (calcâneo -> navicular/cuboide)
    sc.vies = 2
    faixa((14, -10, 9), (14, -15, 10), (29, -6, 3), (29, -12, 6), norm((.2, .3, .9)), LIGAMENTO, bojo=.8)
    # calcaneofibular: da ponta do maléolo para baixo e para trás até a face lateral do calcâneo
    sc.vies = 3
    faixa((-4, -17, 21), (-1, -19, 21), (-17, -37, 16), (-13, -39, 16), norm((0, 0, 1)), TEAL_ESC, bojo=2.2, nv=5)
    # talofibular anterior (ALVO): lâmina larga do maléolo ao colo do tálus, com o feixe médio rompido
    sc.vies = 4
    o0, o1 = (3, 0, 21.5), (5, -12, 20.5)
    i0, i1 = (20, 1, 10), (22, -9, 9.5)
    nrm = norm((.45, .1, .9))
    faixa(o0, o1, i0, i1, nrm, TEAL_L, v0=0, v1=.32, nv=3)
    faixa(o0, o1, i0, i1, nrm, TEAL_L, v0=.68, v1=1, nv=3)
    faixa(o0, o1, i0, i1, nrm, TEAL_L, v0=.32, v1=.68, u0=0, u1=.42, nu=7, nv=3)
    faixa(o0, o1, i0, i1, nrm, TEAL_L, v0=.32, v1=.68, u0=.58, u1=1, nu=7, nv=3)
    # fiapos da ruptura
    sc.vies = 4.5
    for k in range(7):
        vv = .34 + k * .05
        for ua, ub in ((.42, .49), (.58, .51)):
            a = add(lerp3(lerp3(o0, o1, vv), lerp3(i0, i1, vv), ua), mul(nrm, 1.3))
            b = add(lerp3(lerp3(o0, o1, vv + .01 * (k % 3 - 1)), lerp3(i0, i1, vv), ub), mul(nrm, 1.8 + .6 * (k % 2)))
            sc.tubo([a, b], [.4, .1], TEAL_L, n=6, tampas=False)
    o, i = lerp3(o0, o1, .5), lerp3(i0, i1, .5)
    return lerp3(o, i, .5)

def tendoes(sc):
    sc.vies = 5
    # fibular longo e curto: descem atrás do maléolo lateral e viram para a frente
    for dz, dy, r, fim in ((0, 0, 2.6, (24, -29, 3)), (3.2, 2.5, 2.1, (40, -22, 18))):
        sc.tubo([(-15, 120, 15 + dz), (-15, 60, 15 + dz), (-15, 14, 16 + dz * .6), (-15, -10, 17 + dz * .6), (-7, -24 + dy, 20 + dz * .6), (10, -28 + dy, 19 + dz), fim],
                [r * .6, r, r, r, r * .95, r * .9, r * .3], TEND, n=14, fibras=2, fibra_op=.4)
    # retináculo fibular superior
    sc.vies = 6
    sc.tubo([(-8, 6, 21), (-15, 4, 22), (-22, 2, 16)], [(1.2, 3.2), (1.2, 3.2), (1.2, 3.2)], RETIN, n=10, fibras=1, fibra_op=.5, cima=(0, 1, 0))
    # extensores e tibial anterior na frente do tornozelo + retináculo inferior
    sc.vies = 3
    sc.tubo([(17, 220, -8), (17, 90, -9), (16, 30, -12), (18, 10, -14), (30, -4, -14), (42, -12, -16), (46, -16, -20)], [2.4, 2.6, 2.8, 2.6, 2.4, 2.0, 1.0], TEND, n=12)
    for k, z in enumerate((-4, 2, 7, 12)):
        sc.tubo([(12, 220, 5), (13, 84, 4 + z * .2), (14, 24, z * .6), (18, 6, z * .7), (40, -8, z), (70, -20, z * 1.05), (100 - k * 6, -30, z * 1.05), (110 - k * 8, -33, z * 1.05)],
                [1.0, 1.1, 1.1, 1.1, 1.0, .95, .8, .5], TEND, n=10)
    sc.tubo([(10, 18, -16), (14, 20, 0), (12, 18, 16)], [(1.2, 4), (1.2, 4), (1.2, 4)], RETIN, n=10, fibras=1, fibra_op=.5, cima=(0, 1, 0))

def cover_svg(B, BD, LIGHT_BG):
    escuro = sum(int(LIGHT_BG[k:k + 2], 16) for k in (1, 3, 5)) < 300
    sc = Cena(yaw=-42, pitch=14, roll=-3, escala=3.1, centro=(170, 230), luz=(-0.35, 0.75, 0.65),
              fundo=LIGHT_BG, nevoa=.45 if escuro else .3, prof=(-50, 50))
    ossos(sc)
    moles_profundos(sc)
    alvo = ligamentos(sc)
    tendoes(sc)
    hx, hy = sc.projetar(alvo)
    sc.brilho(f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="60" ry="44" fill="{B}" opacity=".45" filter="url(#brilhoT)"/>')
    content = render(sc)
    return frame(content, B, glow=(int(hx), int(hy), 220, 190), fade_v=(0, .08, .3, .9, .99), fade_h=(0, .04, .9, 1),
                 defs_extra=FILTROS_3D, glow_op=.32 if escuro else .42)
