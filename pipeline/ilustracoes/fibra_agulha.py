"""Capa 3D: ventre muscular em corte (vista 3/4) com a agulha de agulhamento a seco
entrando numa banda tensa com ponto-gatilho (verde-água).
Camadas: fascículos musculares empacotados (corte transversal à mostra, com perimísio),
epimísio translúcido envolvendo o ventre, banda tensa em verde-água com nó de contração
(ponto-gatilho), artéria, veia e nervo motor com ramos entrando no músculo, transição
miotendínea e tendão com fibras; agulha de aço com cabo espiralado.
Tema: agulhamento a seco (efeito, limites e segurança). Reaproveitável em temas de
dor muscular, cãibra, DOMS e ponto-gatilho."""
import math
from ilustracoes._base import frame
from ilustracoes._malha3d import (Cena, render, FILTROS_3D, TEAL, TEAL_ESC, MUSCULO, MUSCULO_ESC, TENDAO, NERVO, VASO,
                                  METAL, NUCLEO, Mat, add, mul, norm, sub, cross, lerp3, catmull3)

A0 = (-110.0, -70.0, 110.0)      # centro do corte transversal
A1 = (120.0, 80.0, -120.0)       # fim do tendão
EIXO = [A0, (-40, -22, 46), (36, 26, -30), (92, 62, -88), A1]
TEAL_F = Mat("#10514A", "#46AC9E", "#CFF7F1", spec=.75, exp=46, borda="#E0FFFA", fibra="#EAFFFC", sss=.18)
EPIMISIO = Mat("#5C6E6B", "#C9D9D5", "#FFFFFF", spec=.9, exp=60, op=.2, sss=.4)
VEIA = Mat("#1D2D4A", "#4F6E9E", "#AFC6E8", spec=.6, exp=40)
CABO = Mat("#1F2A2C", "#7D8A8E", "#F2F8FA", spec=1.0, exp=80)
CORTE_M = Mat("#5A1D19", "#B8584B", "#F2A99C", spec=.25, exp=16, sss=.1)
CORTE_T = Mat("#0F4B44", "#3FA394", "#BFF0E8", spec=.4, exp=24, sss=.2)

M = 70
_P = catmull3(EIXO, M)

def _frame(i):
    a = _P[max(i - 1, 0)]; b = _P[min(i + 1, M)]
    T = norm(sub(b, a))
    V0 = norm((0.0, 0.62, 0.78))                       # "topo" do ventre voltado para a câmera e para cima
    V = norm(sub(V0, mul(T, sum(V0[k] * T[k] for k in range(3)))))
    U = cross(V, T)
    return T, U, V

FR = [_frame(i) for i in range(M + 1)]

def R(s):
    """Raio do ventre ao longo do eixo (fusiforme, afinando no tendão)."""
    if s < .78:
        return 30 + 22 * math.sin(math.pi * min(1, (s + .08) / .9)) ** .8
    return 30 * max(0.0, 1 - (s - .78) / .2) ** 1.4 + 4.5

def ponto(s, px, py, rel=1.0):
    i = min(M, max(0, int(round(s * M))))
    T, U, V = FR[i]
    r = R(s) * rel
    return add(_P[i], add(mul(U, px * r), mul(V, py * r)))

# empacotamento hexagonal dos fascículos dentro do círculo unitário
FASC = []
for gy in range(-8, 9):
    for gx in range(-8, 9):
        x = (gx + (gy % 2) * .5) * .19
        y = gy * .19 * .866
        if x * x + y * y < .84 ** 2:
            FASC.append((x, y))

def _banda(px, py):
    return math.hypot(px - .05, py - .5) < .36     # grupo superior: banda tensa

def fasciculos(sc):
    for k, (px, py) in enumerate(FASC):
        banda = _banda(px, py)
        ss = [j / 20 * .86 for j in range(21)]
        pts, raios = [], []
        for s in ss:
            onda = .035 * math.sin(s * 9 + k)                      # leve ondulação do fascículo
            sep = 1 + .22 * max(0, .14 - s) / .14                  # no corte, os fascículos se abrem (dissecação)
            pts.append(ponto(s, (px + onda) * sep, (py + onda * .6) * sep))
            nodo = 1.0
            if banda:
                nodo = 1 + 1.0 * math.exp(-((s - .42) / .07) ** 2) * (1 - .7 * math.hypot(px - .05, py - .5) / .36)
            raios.append(R(s) * .092 * nodo)
        mat = TEAL_F if banda else (MUSCULO if (k * 7) % 3 else MUSCULO_ESC)
        sc.vies = 1.5 if banda else 0
        sc.tubo(pts, raios, mat, n=10, m=36, fibras=3, fibra_op=.3, tampas=False)
        # face de corte (tampa) com cor de corte transversal
        c0 = pts[0]; T, U, V = FR[0]
        anel = [add(c0, add(mul(U, math.cos(2 * math.pi * j / 12) * raios[0]), mul(V, math.sin(2 * math.pi * j / 12) * raios[0])))
                for j in range(12)]
        cm = CORTE_T if banda else CORTE_M
        for j in range(12):
            sc.quad([c0, anel[j], anel[(j + 1) % 12]], cm, dupla=True)

def epimisio(sc):
    sc.vies = 3
    secoes = []
    for j in range(26):
        s = .16 + j / 25 * .7
        secoes.append([ponto(s, math.cos(2 * math.pi * t / 30), math.sin(2 * math.pi * t / 30), 1.02) for t in range(30)])
    sc.loft(secoes, EPIMISIO, fechar_topo=False, fechar_base=False)

def tendao(sc):
    sc.vies = 0
    pts = [ponto(s, 0, 0) for s in (.8, .86, .92, 1.0)]
    sc.tubo(pts, [(9, 6), (6.5, 4.2), (5.5, 3.6), (5.2, 3.4)], TENDAO, n=20, fibras=2, fibra_op=.5)
    # transição miotendínea: lâmina tendínea que entra no ventre
    sc.vies = 3.2
    sc.tubo([ponto(s, 0, .55) for s in (.5, .62, .74, .84)], [(1, .5), (6, 1), (8, 1.2), (6, 1.2)], TENDAO, n=12, fibras=2, fibra_op=.5, cima=(0, 0, 1))

def feixes(sc):
    sc.vies = 4
    art = [ponto(s, -.62, .98) for s in (.12, .3, .5, .7, .88)]
    sc.tubo(art, [2.6, 2.6, 2.4, 2.1, 1.8], VASO, n=12)
    vei = [ponto(s, -.8, .78) for s in (.12, .3, .5, .7, .88)]
    sc.tubo(vei, [3.0, 3.0, 2.8, 2.4, 2.0], VEIA, n=12)
    ner = [ponto(s, .62, 1.0) for s in (.14, .3, .46, .62)]
    sc.tubo(ner, [1.9, 1.9, 1.7, 1.4], NERVO, n=12, fibras=2, fibra_op=.45)
    # ramos entrando no músculo (pedículo neurovascular e placas motoras)
    for s in (.32, .52, .7):
        sc.tubo([ponto(s, -.62, .98), ponto(s + .03, -.5, .9), ponto(s + .06, -.38, .86)], [1.4, 1.0, .6], VASO, n=8)
    for s in (.34, .46):
        sc.tubo([ponto(s, .62, 1.0), ponto(s + .03, .5, .92), ponto(s + .05, .4, .86)], [1.0, .8, .5], NERVO, n=8)

def agulha(sc):
    alvo = ponto(.42, .05, .62)
    d = norm((-0.42, -0.84, -0.34))
    ponta = add(alvo, mul(d, 4))
    base = add(alvo, mul(d, -96))
    # nó de contração (ponto-gatilho) alongado ao longo da banda tensa
    i = int(round(.42 * M)); T, U, V = FR[i]
    sc.vies = 5
    sc.elipsoide(ponto(.42, .05, .62), (6.5, 4.5, 12), NUCLEO, n=20, m=12,
                 rot=lambda p: add(add(mul(U, p[0]), mul(V, p[1])), mul(T, p[2])))
    sc.vies = 2.5
    sc.tubo([ponta, add(alvo, mul(d, -30))], [0.7, 0.8], METAL, n=10, tampas=False)   # trecho dentro do epimísio
    sc.vies = 9
    sc.tubo([add(alvo, mul(d, -30)), base], [0.8, 0.85], METAL, n=10, tampas=False)
    sc.tubo([base, add(base, mul(d, -34))], [2.4, 2.4], CABO, n=14)
    for j in range(1, 12):
        sc.elipsoide(add(base, mul(d, -2.8 * j)), (2.7, 2.7, 2.7), CABO, n=12, m=6)
    sc.elipsoide(add(base, mul(d, -35)), (3.0, 3.0, 3.0), CABO, n=12, m=8)
    return alvo

def cover_svg(B, BD, LIGHT_BG):
    escuro = sum(int(LIGHT_BG[k:k + 2], 16) for k in (1, 3, 5)) < 300
    sc = Cena(yaw=4, pitch=14, roll=-22, escala=1.3, centro=(232, 262), luz=(-0.4, 0.75, 0.6),
              fundo=LIGHT_BG, nevoa=.45 if escuro else .3, prof=(-80, 80))
    fasciculos(sc)
    tendao(sc)
    epimisio(sc)
    feixes(sc)
    alvo = agulha(sc)
    hx, hy = sc.projetar(alvo)
    sc.brilho(f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="70" ry="50" fill="{B}" opacity=".40" filter="url(#brilhoT)"/>')
    content = render(sc)
    content += (f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="14" fill="none" stroke="#E8FFFB" stroke-width="1.1" opacity=".75"/>'
                f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="24" fill="none" stroke="#E8FFFB" stroke-width=".7" opacity=".35"/>')
    return frame(content, B, glow=(int(hx), int(hy) + 20, 230, 200), fade_v=(0, .02, .1, .86, .98), fade_h=(0, .03, .9, 1),
                 defs_extra=FILTROS_3D, glow_op=.32 if escuro else .42)
