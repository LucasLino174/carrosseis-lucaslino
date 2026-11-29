"""Capa 3D: membro inferior de corredor na fase de apoio (joelho levemente fletido),
vista anterolateral 3/4. Tema: treino de força protege o corredor.
Camadas: pelve (crista e espinha ilíaca), fêmur (trocânter, côndilos), patela, tíbia
(platô, tuberosidade, crista), fíbula (cabeça, maléolo), tálus, calcâneo, navicular,
cuboide, cuneiformes, metatarsos e falanges; glúteos médio e máximo; quadríceps em
verde-água (reto femoral, vasto lateral, vasto medial oblíquo) com tendão quadricipital
e ligamento patelar; isquiotibiais (bíceps femoral, semitendíneo), adutores; trato
iliotibial (fáscia lata); tibial anterior, extensores, fibulares; tríceps sural
(gastrocnêmio em verde-água + sóleo) com tendão de Aquiles; retináculo dos extensores;
nervo fibular comum contornando a cabeça da fíbula; veia safena magna."""
import math
from ilustracoes._base import frame
from ilustracoes._malha3d import (Cena, render, FILTROS_3D, OSSO, CORTICAL, TEAL, TEAL_ESC, MUSCULO, MUSCULO_ESC,
                                  TENDAO, LIGAMENTO, NERVO, FASCIA, Mat, add, mul, norm, sub, lerp3)

HIP = (0.0, 200.0, 0.0)      # centro da cabeça do fêmur
KNEE = (46.0, 30.0, 0.0)     # centro do joelho
ANK = (-6.0, -132.0, 0.0)    # centro do tornozelo (tálus)
Z = (0.0, 0.0, 1.0)          # lateral (voltado para a câmera)

def _eixos(a, b):
    d = norm(sub(b, a))
    ant = (-d[1], d[0], 0.0)
    if ant[0] < 0:
        ant = mul(ant, -1)
    return d, ant

D1, A1 = _eixos(HIP, KNEE)   # coxa
D2, A2 = _eixos(KNEE, ANK)   # perna

def C(t, a=0.0, z=0.0):
    """Ponto na coxa: t 0 (quadril) a 1 (joelho), a = anterior, z = lateral."""
    return add(add(lerp3(HIP, KNEE, t), mul(A1, a)), mul(Z, z))

def P(t, a=0.0, z=0.0):
    """Ponto na perna: t 0 (joelho) a 1 (tornozelo)."""
    return add(add(lerp3(KNEE, ANK, t), mul(A2, a)), mul(Z, z))

def F(x, y, z):
    """Pé, relativo ao tornozelo (x à frente, y para cima)."""
    return (ANK[0] + x, ANK[1] + y, ANK[2] + z)

TEAL_Q = Mat("#12524A", "#4BB0A2", "#CFF6F0", spec=.7, exp=44, borda="#DFFFF9", fibra="#E9FFFC", sss=.16)
VEIA = Mat("#1D2D4A", "#4F6E9E", "#AFC6E8", spec=.6, exp=40)
TRATO = Mat("#6E7F7B", "#CBD8D4", "#F6FBFA", spec=.75, exp=50, fibra="#FFFFFF", op=.78, sss=.25)
RETIN = Mat("#6E7F7B", "#D3DEDB", "#FFFFFF", spec=.6, exp=40, fibra="#FFFFFF", op=.7)

def ossos(sc):
    sc.vies = -10
    # pelve (asa do ílio, só a parte de cima do quadro)
    def ilio(p, th, ph):
        x, y, z = p
        return (x * (1 + .25 * (y > 0)), y, z * .45)
    sc.elipsoide((-6, 236, -4), (34, 26, 22), OSSO, n=30, m=14, deform=ilio)
    sc.elipsoide((26, 222, 6), (6, 6, 6), CORTICAL, n=18, m=10)            # espinha ilíaca anterossuperior
    sc.elipsoide(HIP, (13, 13, 13), CORTICAL, n=26, m=14)                  # cabeça do fêmur
    sc.tubo([HIP, C(.03, -4, 12), C(.08, -5, 16)], [7, 7, 8], OSSO, n=22)  # colo
    sc.elipsoide(C(.07, -6, 17), (9, 11, 8), CORTICAL, n=22, m=12)         # trocânter maior
    sc.tubo([C(.06, -4, 13), C(.35, 0, 6), C(.7, -1, 3), C(.9, -2, 1)], [8, 6.6, 6.8, 9], OSSO, n=24)
    # côndilos femorais
    sc.elipsoide(C(.97, -5, 9), (11, 12, 9), CORTICAL, n=24, m=12)
    sc.elipsoide(C(.97, -5, -9), (11, 12, 9.5), CORTICAL, n=24, m=12)
    # patela (sesamoide oval, face anterior abaulada)
    sc.vies = -10
    # tíbia: platô largo, tuberosidade, diáfise triangular, maléolo medial
    sc.elipsoide(P(.045, -1, 0), (13, 6, 15), CORTICAL, n=28, m=12)       # platô tibial
    sc.elipsoide(P(.11, 9, 1), (5, 6, 4), CORTICAL, n=18, m=10)            # tuberosidade da tíbia
    sc.tubo([P(.04, 0, -1), P(.3, 3, -3), P(.7, 2, -4), P(.95, 0, -4)], [11, 7.2, 6.4, 9], OSSO, n=26,
            perfil=lambda th, t: 1 + .18 * math.cos(th) ** 8)               # crista anterior
    sc.elipsoide(P(.99, 1, -10), (6, 8, 5), CORTICAL, n=18, m=10)         # maléolo medial
    # fíbula: cabeça posterolateral, diáfise fina, maléolo lateral
    sc.elipsoide(P(.07, -8, 12), (5.5, 5.5, 5.5), CORTICAL, n=18, m=10)
    sc.tubo([P(.07, -8, 12), P(.4, -6, 11), P(.8, -4, 11), P(.98, -3, 11)], [4, 2.8, 3.0, 4.4], OSSO, n=18)
    sc.elipsoide(P(1.0, -3, 11), (5.5, 9, 4.5), CORTICAL, n=18, m=10)
    # pé: tálus, calcâneo, navicular, cuboide, cuneiformes, metatarsos, falanges
    sc.elipsoide(F(4, -4, 0), (13, 9, 10), CORTICAL, n=26, m=12)
    def calc(p, th, ph):
        x, y, z = p
        return (x, y + 4 * math.exp(-((x + 14) / 7) ** 2) * (y > 0), z * (1 - .1 * (x < -8)))
    sc.elipsoide(F(-10, -16, 2), (22, 11, 10), OSSO, n=30, m=14, deform=calc)
    sc.elipsoide(F(20, -8, -4), (7, 8, 8), OSSO, n=20, m=10)
    sc.elipsoide(F(18, -16, 8), (8, 7, 7), OSSO, n=20, m=10)
    for z in (-8, -2, 4):
        sc.elipsoide(F(30, -10 - (z + 8) * .3, z), (7, 6, 4), OSSO, n=18, m=8)
    for k, z in enumerate((-9, -4, 1, 6, 10.5)):
        a = F(36, -12 - k * .9, z * .9); b = F(58, -21 - k * .6, z); c = F(78, -28 - k * .4, z * 1.05)
        sc.tubo([a, b, c], [4.2 - k * .3, 2.8 - k * .15, 3.4 - k * .2], OSSO, n=16)
        sc.elipsoide(c, (4.4 - k * .3, 4 - k * .3, 4 - k * .3), CORTICAL, n=14, m=8)
        d = F(90 - k * 2.5, -30 - k * .3, z * 1.05); e = F(99 - k * 4, -31, z * 1.05)
        sc.tubo([c, d, e], [2.8 - k * .2, 2.4 - k * .2, 2.2 - k * .2], CORTICAL, n=12)

def musculos_profundos(sc):
    sc.vies = -6
    # glúteo médio (leque sobre o ílio até o trocânter)
    sc.tubo([(-28, 242, 4), (-12, 226, 12), (6, 212, 18), C(.07, -6, 22)], [14, 16, 12, 6], MUSCULO_ESC, n=28, fibras=2, fibra_op=.28)
    # adutores (face medial, atrás do vasto medial)
    sc.tubo([C(.02, -4, -14), C(.3, -2, -16), C(.6, -4, -12), C(.85, -6, -8)], [10, 14, 11, 4], MUSCULO_ESC, n=26, fibras=2, fibra_op=.25)
    # sóleo (largo, por baixo do gastrocnêmio)
    sc.tubo([P(.1, -10, 6), P(.35, -18, 4), P(.6, -16, 3), P(.8, -11, 2), P(.9, -9, 1)], [(13, 12), (18, 16), (16, 14), (8, 7), (3.5, 3.5)],
            MUSCULO_ESC, n=30, fibras=2, fibra_op=.26)
    # tendão de Aquiles até a tuberosidade do calcâneo
    sc.tubo([P(.62, -14, 2), P(.82, -11, 2), P(.95, -10, 1), F(-26, -8, 2), F(-30, -16, 2)], [(6, 3), (4.5, 3.2), (3.6, 3.4), (4, 3.4), (5, 3.6)],
            TENDAO, n=20, fibras=2, fibra_op=.45)

def musculos(sc):
    sc.vies = 0
    # glúteo máximo (por trás, grande e diagonal)
    sc.tubo([(-40, 238, -2), (-36, 210, 10), (-24, 184, 16), C(.22, -12, 16)], [16, 22, 18, 7], MUSCULO, n=30, fibras=2, fibra_op=.3)
    # isquiotibiais: bíceps femoral (lateral) e semitendíneo
    sc.tubo([C(.05, -14, 2), C(.3, -17, 9), C(.6, -16, 11), C(.85, -12, 12), P(.06, -9, 13)], [8, 15, 17, 12, 4], MUSCULO, n=32, fibras=2, fibra_op=.3)
    sc.tubo([C(.05, -14, -6), C(.35, -18, -6), C(.65, -16, -6), C(.9, -12, -8)], [8, 14, 13, 4], MUSCULO_ESC, n=28, fibras=2, fibra_op=.26)
    # perna anterior/lateral: tibial anterior, extensor longo dos dedos, fibulares
    sc.tubo([P(.03, 5, 7), P(.12, 8, 6), P(.3, 9.5, 6), P(.6, 7.5, 5), P(.8, 6, 3)], [2, 8, 11, 8, 3.5], MUSCULO, n=28, fibras=2, fibra_op=.3)
    sc.tubo([P(.8, 6, 3), P(.95, 7, 1), F(14, 2, -6), F(26, -6, -9)], [2.2, 2.0, 1.9, 1.8], TENDAO, n=12)
    sc.vies = -1
    sc.tubo([P(.04, 0, 10), P(.14, 2, 11), P(.4, 3, 12), P(.7, 3, 10), P(.85, 4, 8)], [2, 6, 8, 6, 3], MUSCULO_ESC, n=26, fibras=2, fibra_op=.28)
    for k, z in enumerate((-2, 3, 7.5)):
        sc.tubo([P(.85, 4, 7), P(.97, 6, 5), F(22, -2, z), F(44, -10, z * 1.3), F(70, -22, z * 1.4)], [1.6, 1.5, 1.3, 1.2, 1.1], TENDAO, n=10)
    sc.vies = 0
    sc.tubo([P(.05, -6, 14), P(.14, -4, 15), P(.4, -4, 16), P(.7, -4, 15), P(.88, -4, 13)], [2, 7, 9.5, 7, 3], MUSCULO, n=26, fibras=2, fibra_op=.3)
    sc.tubo([P(.88, -4, 13), P(1.0, -7, 14), F(4, -10, 15), F(22, -16, 12)], [2.0, 2.0, 1.9, 1.8], TENDAO, n=12)
    # retináculo dos extensores (faixa translúcida no tornozelo)
    sc.vies = 2
    sc.tubo([P(.9, 9, -6), P(.9, 9, 4), P(.9, 2, 13)], [(1.4, 4.5), (1.4, 4.5), (1.4, 4.5)], RETIN, n=12, fibras=2, fibra_op=.5, cima=(0, 1, 0))

def quadriceps(sc):
    sc.vies = 1
    # vasto lateral (maior, lateral) - verde-água
    sc.tubo([C(.05, -2, 18), C(.25, 4, 21), C(.5, 7, 20), C(.75, 7, 16), C(.9, 9, 10)], [(11, 10), (18, 16), (20, 18), (16, 14), (6, 5)],
            TEAL_Q, n=36, fibras=2, fibra_op=.4)
    # vasto medial oblíquo (gota medial, perto do joelho)
    sc.tubo([C(.45, 4, -10), C(.7, 8, -13), C(.86, 11, -10), C(.94, 13, -5)], [6, 14, 13, 5], TEAL_ESC, n=30, fibras=2, fibra_op=.35)
    sc.vies = 2
    # reto femoral (anterior, fusiforme, por cima dos vastos)
    sc.tubo([(22, 214, 4), C(.12, 12, 4), C(.4, 17, 4), C(.7, 16, 3), C(.86, 14, 2)], [3, 10, 14, 11, 4.5], TEAL_Q, n=34, fibras=2, fibra_op=.42)
    # tendão quadricipital -> patela -> ligamento patelar -> tuberosidade da tíbia
    sc.vies = 2.5
    sc.tubo([C(.78, 12, 3), C(.84, 13.5, 2.5), C(.9, 15, 2), C(.95, 16.5, 1)], [(2.5, 1.8), (6.5, 3.2), (7, 3.4), (5, 3)], TENDAO, n=22, fibras=2, fibra_op=.5)
    sc.tubo([C(1.0, 16, 1), C(1.04, 15, 1), P(.06, 12, 1), P(.11, 10.5, 1), P(.13, 10, 1)], [(3, 2.4), (4.8, 3.0), (4.4, 2.8), (4.6, 3.0), (2.4, 2)], TENDAO, n=22, fibras=2, fibra_op=.55)
    # patela por cima dos tendões (os tendões se fundem nos polos)
    sc.vies = 3.2
    def pat(p, th, ph):
        x, y, z = p
        return (x, y * (1 - .18 * (y < 0)), z * (1.15 if z > 0 else .7))
    sc.elipsoide(C(.97, 16, 1), (9.5, 11.5, 5), CORTICAL, n=26, m=14, deform=pat)
    # gastrocnêmio (cabeças lateral e medial) - verde-água
    sc.vies = 1
    sc.tubo([C(.93, -12, 10), P(.12, -17, 9), P(.3, -21, 8), P(.48, -18, 6), P(.62, -15, 4)], [6, 14, 17, 11, 3.5], TEAL_Q, n=32, fibras=2, fibra_op=.4)
    sc.tubo([C(.93, -12, -9), P(.12, -17, -8), P(.32, -21, -6), P(.52, -17, -3), P(.65, -15, 1)], [6, 14, 17, 11, 3.5], TEAL_ESC, n=32, fibras=2, fibra_op=.35)

def fascia_e_feixes(sc):
    # trato iliotibial: faixa larga da crista ilíaca/glúteo até o tubérculo de Gerdy
    sc.vies = 3
    sc.tubo([(-6, 222, 18), C(.1, -2, 26), C(.4, 1, 25), C(.75, 1, 21), C(.95, 2, 15), P(.08, 3, 13)],
            [(9, 1.4), (8, 1.4), (6.5, 1.3), (5.5, 1.3), (5, 1.3), (4, 1.4)], TRATO, n=16, fibras=2, fibra_op=.55, cima=(0, 0, 1))
    # veia safena magna (face medial, discreta)
    sc.vies = -1
    sc.tubo([C(.2, 6, -18), C(.6, 2, -18), C(.95, -4, -14), P(.4, 2, -12), P(.95, 6, -11)], [1.3, 1.4, 1.4, 1.3, 1.2], VEIA, n=12)

def cover_svg(B, BD, LIGHT_BG):
    escuro = sum(int(LIGHT_BG[k:k + 2], 16) for k in (1, 3, 5)) < 300
    sc = Cena(yaw=-34, pitch=8, roll=-6, escala=1.42, centro=(196, 230), luz=(-0.5, 0.7, 0.6),
              fundo=LIGHT_BG, nevoa=.45 if escuro else .3, prof=(-60, 60))
    ossos(sc)
    musculos_profundos(sc)
    musculos(sc)
    quadriceps(sc)
    fascia_e_feixes(sc)
    qx, qy = sc.projetar(C(.45, 10, 10))
    gx, gy = sc.projetar(P(.3, -22, 4))
    sc.brilho(f'<ellipse cx="{qx:.1f}" cy="{qy:.1f}" rx="60" ry="95" fill="{B}" opacity=".32" filter="url(#brilhoT)"/>'
              f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="40" ry="60" fill="{B}" opacity=".26" filter="url(#brilhoT)"/>')
    content = render(sc)
    return frame(content, B, glow=(205, 245, 210, 230), fade_v=(0, .03, .12, .86, .97), fade_h=(0, .04, .9, 1),
                 defs_extra=FILTROS_3D, glow_op=.30 if escuro else .40)
