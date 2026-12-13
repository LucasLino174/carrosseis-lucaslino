"""Gera o carrossel do @lucaslino.fisio a partir de uma spec JSON.

Uso:
    python3 pipeline/build.py carrosseis/<pasta>/spec.json
Saída (na mesma pasta da spec):
    carrossel.html   prévia com moldura do Instagram (arraste para o lado)
    slide_N.png      1080x1350
    slide_N.jpg      1080x1350, o formato que vai para o Instagram

Marcação de texto dentro da spec:
    **texto**   destaque em verde-água (negrito colorido)
    ==texto==   bloco de destaque atrás do texto (só na manchete da capa)
"""
import asyncio, base64, importlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

# ---------------- Identidade visual (não alterar sem pedir ao Lucas) ----------------
B = "#6CC3B7"         # verde-água principal
BL = "#A6DDD5"        # verde-água claro
BD = "#2B7E73"        # verde-água escuro
LIGHT_BG = "#F2F6F5"
LIGHT_BORDER = "#DFE8E6"
DARK_BG = "#111718"
GRAY = "#6B7775"
INK = "#111718"
# Cores complementares (combinam com o verde-água; usar com moderação, quando o tema pedir)
CORAL = "#6B7775"      # grafite da logo: "mito", "erro", alerta (sem terracota)
AREIA = "#E3EDEB"      # névoa verde-água (fundo claro frio)
AREIA_BORDA = "#CFDDDA"
MARINHO = "#152A2B"    # petróleo escuro (verde-água muito escuro)
OCRE = "#A6DDD5"       # verde-água claro (destaque pontual)
HANDLE = "@lucaslino.fisio"
NOME = "Lucas Lino"
AVATAR = "data:image/jpeg;base64," + base64.b64encode((ROOT / "assets/avatar.jpg").read_bytes()).decode()

def _img(name):
    f = ROOT / "assets" / name
    if not f.exists():  # logo ausente: o slide sai sem ela (avisar o Lucas)
        print(f"AVISO: {f} não encontrado; gerando sem esta logo.")
        return None
    return "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode()

def logo_img(src, style):
    return f'<img src="{src}" style="{style}"/>' if src else ""
LOGO_H = _img("logo_horizontal.png"); LOGO_H_W = _img("logo_horizontal_branco.png")
LOGO_S = _img("logo_simbolo.png"); LOGO_S_W = _img("logo_simbolo_branco.png")

FONT_DIRS = [Path("/usr/share/fonts/truetype/google-fonts"), ROOT / "assets/fonts"]
def _font(weight, file):
    for d in FONT_DIRS:
        if (d / file).exists():
            data = base64.b64encode((d / file).read_bytes()).decode()
            return ("@font-face{font-family:'Poppins';font-weight:%d;font-style:normal;"
                    "src:url(data:font/ttf;base64,%s) format('truetype');}" % (weight, data))
    return ""
def _wfont(family, weight, style, file):
    f = ROOT / "assets/fonts" / file
    if not f.exists():
        return ""
    data = base64.b64encode(f.read_bytes()).decode()
    return ("@font-face{font-family:'%s';font-weight:%d;font-style:%s;src:url(data:font/woff2;base64,%s) format('woff2');}" % (family, weight, style, data))
FONTS_EXTRA = (_wfont("Oswald", 700, "normal", "oswald-latin-700-normal.woff2") + _wfont("Oswald", 600, "normal", "oswald-latin-600-normal.woff2") +
               _wfont("Caveat", 700, "normal", "caveat-latin-700-normal.woff2") +
               _wfont("Playfair Display", 700, "normal", "playfair-display-latin-700-normal.woff2") +
               _wfont("Playfair Display", 700, "italic", "playfair-display-latin-700-italic.woff2"))
FONT_IMPACTO = "'Oswald','Poppins',sans-serif"       # condensada gigante, caixa alta
FONT_SERIFA = "'Playfair Display',Georgia,serif"      # elegante, itálico para ênfase
FONT_SCRIPT = "'Caveat','Poppins',cursive"            # manuscrita, só como acento
FONTS = "".join(_font(w, f) for w, f in [(300, "Poppins-Light.ttf"), (400, "Poppins-Regular.ttf"),
                                           (500, "Poppins-Medium.ttf"), (700, "Poppins-Bold.ttf")])

def pal(light):
    if light == "areia":
        c = pal(True); c.update(bg=f"background:{AREIA};", line=AREIA_BORDA, box_bg="#FBF7F1", box_border=AREIA_BORDA,
                                pill=f"background:rgba(43,126,115,0.14);color:{BD};", mode="light", base=AREIA)
        return c
    if light == "marinho":
        c = pal(False); c.update(bg=f"background:radial-gradient(120% 90% at 0% 100%, #24474A 0%, {MARINHO} 60%);",
                                 box_bg="rgba(255,255,255,0.06)", pill=f"background:rgba(166,221,213,0.16);color:{OCRE};", mode="dark", base=MARINHO)
        return c
    if light == "teal":
        return dict(bg=f"background:linear-gradient(160deg, #23685F 0%, {BD} 55%, #3E9A8E 100%);", title="#fff",
                    text="rgba(255,255,255,0.82)", strong="#fff", accent="#0E2422", accent2="#fff", line="rgba(255,255,255,0.18)",
                    muted="rgba(255,255,255,0.6)", handle="rgba(255,255,255,0.9)",
                    pill="background:rgba(255,255,255,0.18);color:#fff;", track="rgba(255,255,255,0.2)",
                    count="rgba(255,255,255,0.6)", arrow_bg="rgba(255,255,255,0.08)", arrow="rgba(255,255,255,0.5)",
                    box_bg="rgba(255,255,255,0.12)", box_border="rgba(255,255,255,0.2)", icon_bg="rgba(255,255,255,0.15)",
                    fill="#fff", mode="teal", base=BD)
    if light:
        return dict(bg=f"background:{LIGHT_BG};", title=INK, text=GRAY, strong=INK, accent=BD, accent2=B,
                    line=LIGHT_BORDER, muted="rgba(17,23,24,0.45)", handle="rgba(17,23,24,0.75)",
                    pill=f"background:rgba(43,126,115,0.12);color:{BD};", track="rgba(0,0,0,0.08)",
                    count="rgba(0,0,0,0.35)", arrow_bg="rgba(0,0,0,0.05)", arrow="rgba(0,0,0,0.28)",
                    box_bg="#fff", box_border=LIGHT_BORDER, icon_bg="rgba(43,126,115,0.10)", fill=B, mode="light", base=LIGHT_BG)
    return dict(bg=f"background:radial-gradient(120% 90% at 100% 0%, #1E2829 0%, {DARK_BG} 55%);", title="#fff",
                text="rgba(255,255,255,0.6)", strong="#fff", accent=B, accent2=B, line="rgba(255,255,255,0.08)",
                muted="rgba(255,255,255,0.45)", handle="rgba(255,255,255,0.8)",
                pill=f"background:rgba(108,195,183,0.14);color:{BL};", track="rgba(255,255,255,0.12)",
                count="rgba(255,255,255,0.4)", arrow_bg="rgba(255,255,255,0.06)", arrow="rgba(255,255,255,0.35)",
                box_bg="rgba(0,0,0,0.25)", box_border="rgba(255,255,255,0.08)", icon_bg="rgba(108,195,183,0.12)", fill=B, mode="dark", base=DARK_BG)

def md(text, c):
    """**x** vira destaque colorido."""
    return re.sub(r"\*\*(.+?)\*\*", lambda m: f'<span style="color:{c["accent"]};font-weight:700">{m.group(1)}</span>', text or "")

def md_strong(text, c):
    return re.sub(r"\*\*(.+?)\*\*", lambda m: f'<b style="color:{c["strong"]}">{m.group(1)}</b>', text or "")

ICONS = {
    "carga": '<path d="M6 7h12l-1.5 12h-9z"/><path d="M9 7a3 3 0 0 1 6 0"/>',
    "cadeira": '<path d="M7 3v9h10"/><path d="M7 12v8M17 12v8M7 16h10"/>',
    "lua": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    "escudo": '<path d="M12 3l7 3v5c0 5-3.5 8-7 10-3.5-2-7-5-7-10V6z"/>',
    "livro": '<path d="M6 4h12v16l-6-3-6 3z"/>',
    "lampada": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9V16h7v-2.1A6 6 0 0 0 12 3z"/>',
    "pulso": '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    "lupa": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
    "pessoa": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "alvo": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/>',
    "corrida": '<circle cx="14" cy="4.5" r="2"/><path d="M8 21l3-6 3 2v5M6 11l3-3 4 1 3 4 3 1"/>',
    "haltere": '<path d="M6 8v8M18 8v8M3 10v4M21 10v4M6 12h12"/>',
    "relogio": '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/>',
    "coracao": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8z"/>',
    "check": '<path d="M5 12l5 5 9-10"/>',
    "alerta": '<path d="M12 3l9 16H3z"/><path d="M12 10v4M12 17h.01"/>',
    "equilibrio": '<path d="M12 3v18M5 7h14M5 7l-3 6h6zM19 7l-3 6h6z"/>',
    "articulacao": '<circle cx="12" cy="12" r="3"/><path d="M12 3v6M12 15v6"/>',
}
def icon(name, color, size=18):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS.get(name, ICONS["check"])}</svg>')


# ---------------- Recursos "menos cara de IA": grão, papel rasgado, contorno gigante, panorâmica ----------------
import random
_GRAO = ("data:image/svg+xml;utf8," +
         "%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .55 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")

def grao(c, forca=1.0):
    """Textura de papel/grão por cima do fundo (abaixo do texto)."""
    op = (0.10 if c["mode"] == "light" else 0.16) * forca
    blend = "multiply" if c["mode"] == "light" else "screen"
    return f'<div style="position:absolute;inset:0;background:url(\\"{_GRAO}\\");opacity:{op};mix-blend-mode:{blend};pointer-events:none;z-index:1;"></div>'

def _borda_rasgada(seed, largura=420, amp=9, passo=9):
    rnd = random.Random(seed)
    pts, x = [], 0
    while x <= largura:
        pts.append((x, rnd.uniform(-amp, amp) + rnd.choice([0, 0, 3, -3])))
        x += rnd.uniform(passo * .5, passo * 1.5)
    return pts

def papel_rasgado(lado, cor, tamanho=130, seed=1, c=None):
    """Faixa de papel rasgado numa borda ('topo' ou 'base'): curva suave deformada por turbulência
    (borda orgânica e fibrosa), camada branca irregular por baixo e sombra suave."""
    rnd = random.Random(seed)
    meio = tamanho / 2
    pts, x = [], -20
    while x <= 440:
        pts.append((x, meio + rnd.uniform(-14, 14)))
        x += rnd.uniform(38, 70)
    def curva(dy):
        d = f"M{pts[0][0]:.0f},{pts[0][1] + dy:.1f}"
        for k in range(1, len(pts)):
            x0, y0 = pts[k-1]; x1, y1 = pts[k]; xm = (x0 + x1) / 2
            d += f" C{xm:.0f},{y0 + dy:.1f} {xm:.0f},{y1 + dy:.1f} {x1:.0f},{y1 + dy:.1f}"
        return d
    fecho = f" L440,{tamanho + 20} L-20,{tamanho + 20} Z" if lado == "base" else " L440,-20 L-20,-20 Z"
    off = -9 if lado == "base" else 9
    pos = "bottom:0;" if lado == "base" else "top:0;"
    fid = f"rg{seed}{lado}"
    return (f'<svg style="position:absolute;left:0;{pos}z-index:2;overflow:visible" width="420" height="{tamanho}" viewBox="0 0 420 {tamanho}">'
            f'<defs><filter id="{fid}" x="-5%" y="-30%" width="110%" height="160%"><feTurbulence type="fractalNoise" baseFrequency="0.035 0.09" numOctaves="4" seed="{seed}" result="n"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="n" scale="16" xChannelSelector="R" yChannelSelector="G"/></filter>'
            f'<filter id="{fid}s" x="-5%" y="-30%" width="110%" height="160%"><feTurbulence type="fractalNoise" baseFrequency="0.05 0.12" numOctaves="3" seed="{seed+7}" result="n"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="n" scale="12" result="d"/><feGaussianBlur in="d" stdDeviation="2.4"/></filter></defs>'
            f'<path d="{curva(off)}{fecho}" fill="#000" opacity=".28" transform="translate(0,{-3 if lado=="base" else 3})" filter="url(#{fid}s)"/>'
            f'<path d="{curva(off)}{fecho}" fill="#F7F4EE" filter="url(#{fid})"/>'
            f'<path d="{curva(0)}{fecho}" fill="{cor}" filter="url(#{fid})"/></svg>')

def palavra_fundo(texto, c, tamanho=220, x=-20, y=60, rot=0, vertical=False, cheio=False):
    """Palavra gigante em contorno (outline), cortada pela borda, ao fundo do slide."""
    cor = "rgba(43,126,115,0.28)" if c["mode"] == "light" else "rgba(108,195,183,0.30)"
    if c["mode"] == "teal":
        cor = "rgba(255,255,255,0.28)"
    fill = cor.replace("0.28", "0.10").replace("0.30", "0.10") if cheio else "transparent"
    wm = "writing-mode:vertical-rl;" if vertical else ""
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;z-index:2;font-family:{FONT_IMPACTO};font-weight:700;font-size:{tamanho}px;line-height:.9;'
            f'letter-spacing:-2px;text-transform:uppercase;white-space:nowrap;color:{fill};-webkit-text-stroke:1.6px {cor};transform:rotate({rot}deg);transform-origin:left top;{wm}pointer-events:none;">{texto}</div>')

def painel_vidro(inner, c, extra=""):
    """Cartão translúcido (vidro) com borda fina e sombra suave."""
    if c["mode"] == "light":
        bg, br = "rgba(255,255,255,0.62)", "rgba(43,126,115,0.18)"
    else:
        bg, br = "rgba(255,255,255,0.09)", "rgba(255,255,255,0.20)"
    return (f'<div style="background:{bg};border:1px solid {br};border-radius:16px;backdrop-filter:blur(8px);'
            f'box-shadow:0 10px 28px rgba(0,0,0,{0.08 if c["mode"]=="light" else 0.28});padding:16px 18px;{extra}">{inner}</div>')

def _pontes_auto(spec, total):
    cfg = spec.get("pontes")
    if not cfg:
        return []
    mods = cfg["modelos"]; ys = cfg.get("y", [140, 380]); pulos = set(cfg.get("pular", []))
    out = []
    for k in range(1, total - 1):                # divisa entre o slide k e o k+1 (base 1); não liga o CTA
        if k in pulos:
            continue
        if cfg.get("faixa", True):
            cores = cfg.get("cores_faixa", [BD, "#3E9A8E", "#1E5F57"])
            out.append({"de": k, "tipo": "rasgo_h", "y": ys[(k - 1) % len(ys)], "espessura": cfg.get("espessura_faixa", 128),
                        "cor": cores[(k - 1) % len(cores)], "seed": 11 + k})
        out.append({"de": k, "tipo": "bolha", "ilustracao": mods[(k - 1) % len(mods)], "y": ys[(k - 1) % len(ys)],
                    "raio": cfg.get("raio", 74), "escala": cfg.get("escala", 0.6), "ox": cfg.get("ox", 0), "oy": cfg.get("oy", 0)})
    return out

def panoramica(spec, i, total, c=None):
    """Elementos que atravessam a divisa entre o slide N e o N+1.
    Em spec: "panoramicas": [{"de": 2, "tipo": "palavra"|"fita"|"seta", "texto": "FORÇA", ...}] (de = nº do slide, base 1)."""
    out = ""
    for p in list(spec.get("panoramicas", [])) + _pontes_auto(spec, total):
        a = p["de"] - 1
        if i not in (a, a + 1):
            continue
        off = 0 if i == a else -420          # slide A mostra a metade esquerda; B, a direita
        cor = p.get("cor", B)
        y = p.get("y", 250)
        if p["tipo"] == "palavra":
            el = (f'<div style="position:absolute;left:{p.get("x", 20)}px;top:{y}px;font-family:{FONT_IMPACTO};font-weight:700;font-size:{p.get("tamanho", 230)}px;line-height:.9;letter-spacing:-3px;'
                  f'text-transform:uppercase;white-space:nowrap;color:transparent;-webkit-text-stroke:2px {cor};opacity:{p.get("opacidade", .55)};">{p["texto"]}</div>')
        elif p["tipo"] == "fita":
            el = (f'<svg style="position:absolute;left:0;top:0" width="840" height="525" viewBox="0 0 840 525"><path d="M-10 {y+60} C 200 {y-90}, 330 {y+190}, 420 {y+40} S 640 {y-120}, 850 {y+30}" '
                  f'fill="none" stroke="{cor}" stroke-width="{p.get("espessura", 14)}" stroke-linecap="round" opacity=".9"/>'
                  f'<path d="M-10 {y+60} C 200 {y-90}, 330 {y+190}, 420 {y+40} S 640 {y-120}, 850 {y+30}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2" stroke-linecap="round" transform="translate(0,-4)"/></svg>')
        elif p["tipo"] == "arte":  # modelo 3D que atravessa a divisa (a mesma peça aparece nos dois slides)
            mod = importlib.import_module("ilustracoes." + p["ilustracao"])
            bgc = c.get("base", LIGHT_BG) if c else LIGHT_BG
            el = (f'<div style="position:absolute;left:{p.get("x", 105)}px;top:{p.get("y", -40)}px;width:420px;height:525px;transform:scale({p.get("escala", 1.5)});transform-origin:0 0;'
                  f'-webkit-mask-image:radial-gradient(closest-side,#000 70%,transparent 100%);mask-image:radial-gradient(closest-side,#000 70%,transparent 100%);">{mod.cover_svg(B, BD, bgc)}</div>')
        elif p["tipo"] == "bolha":  # esfera de vidro com modelo 3D, metade em cada slide (ponte entre páginas)
            mod = importlib.import_module("ilustracoes." + p["ilustracao"])
            bgc = c.get("base", LIGHT_BG) if c else LIGHT_BG
            r = p.get("raio", 78); cx = 420; cy = y
            esc = p.get("escala", 0.62)
            cid = f"bol{a}{i}"
            el = (f'<svg style="position:absolute;left:0;top:0" width="840" height="525" viewBox="0 0 840 525"><defs>'
                  f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
                  f'<radialGradient id="{cid}g" cx="35%" cy="30%"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".55" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="{cor}" stop-opacity=".18"/></radialGradient>'
                  f'<filter id="{cid}s" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="10" stdDeviation="9" flood-color="#000" flood-opacity=".25"/></filter></defs>'
                  f'<circle cx="{cx}" cy="{cy}" r="{r+16}" fill="none" stroke="{cor}" stroke-width="1.4" stroke-dasharray="3 6" opacity=".7"/>'
                  f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{bgc}" filter="url(#{cid}s)"/>'
                  f'<foreignObject x="0" y="0" width="840" height="525" clip-path="url(#{cid})"><div xmlns="http://www.w3.org/1999/xhtml" style="position:absolute;left:{cx - r + p.get("ox", 0)}px;top:{cy - r + p.get("oy", 0)}px;width:420px;height:525px;transform:scale({esc});transform-origin:0 0;">{mod.cover_svg(B, BD, bgc)}</div></foreignObject>'
                  f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{cid}g)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{cor}" stroke-width="3"/></svg>')
        elif p["tipo"] in ("rasgo_h", "rasgo_v"):
            el = faixa_rasgada("h" if p["tipo"] == "rasgo_h" else "v", y if p["tipo"] == "rasgo_h" else 420, p.get("espessura", 120 if p["tipo"] == "rasgo_h" else 70),
                               p.get("cor", BD), seed=p.get("seed", a + 3), opacidade=p.get("opacidade", .94))
        else:  # seta que cruza a divisa
            el = (f'<svg style="position:absolute;left:0;top:0" width="840" height="525" viewBox="0 0 840 525"><path d="M300 {y} L 520 {y}" stroke="{cor}" stroke-width="5" stroke-linecap="round"/>'
                  f'<path d="M495 {y-20} L 525 {y} L 495 {y+20}" fill="none" stroke="{cor}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>')
        out += f'<div style="position:absolute;left:{off}px;top:0;width:840px;height:525px;z-index:3;pointer-events:none;">{el}</div>'
    return out



def faixa_rasgada(orient, centro, espessura, cor, seed=1, total=840, altura=525, opacidade=.94):
    """Faixa de papel rasgado que atravessa a divisa. orient 'h': horizontal (y=centro, atravessa os 2 slides);
    'v': vertical (x=centro, de cima a baixo). Bordas orgânicas por turbulência, borda branca e sombra."""
    rnd = random.Random(seed)
    L = total if orient == "h" else altura
    def borda(off):
        pts, t = [], -30
        while t <= L + 30:
            pts.append((t, off + rnd.uniform(-7, 7)))
            t += rnd.uniform(40, 80)
        return pts
    a = borda(-espessura / 2); b = borda(espessura / 2)
    def trilho(pts, rev=False):
        pts = pts[::-1] if rev else pts
        d = ""
        for k, (t, o) in enumerate(pts):
            d += (f"M" if k == 0 else " L") + (f"{t:.0f},{centro + o:.1f}" if orient == "h" else f"{centro + o:.1f},{t:.0f}")
        return d
    poligono = trilho(a) + " " + trilho(b, True).replace("M", "L", 1) + " Z"
    fid = f"fr{seed}{orient}"
    filtro = (f'<defs><filter id="{fid}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.04 0.1" numOctaves="4" seed="{seed}" result="n"/>'
              f'<feDisplacementMap in="SourceGraphic" in2="n" scale="14"/></filter>'
              f'<filter id="{fid}s" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.05 0.12" numOctaves="3" seed="{seed+5}" result="n"/>'
              f'<feDisplacementMap in="SourceGraphic" in2="n" scale="10" result="d"/><feGaussianBlur in="d" stdDeviation="3"/></filter></defs>')
    # camada branca (miolo do papel) levemente maior, sombra e cor por cima
    esp2 = espessura + 12
    return (f'<svg style="position:absolute;left:0;top:0" width="{total if orient=="h" else 840}" height="{altura}" viewBox="0 0 {total if orient=="h" else 840} {altura}">{filtro}'
            f'<g transform="translate(0,5)" filter="url(#{fid}s)" opacity=".3"><path d="{poligono}" fill="#000"/></g>'
            f'<path d="{poligono}" fill="#F7F4EE" filter="url(#{fid})" transform="{"translate(0,-4)" if orient=="h" else "translate(-4,0)"}"/>'
            f'<path d="{poligono}" fill="{cor}" opacity="{opacidade}" filter="url(#{fid})"/></svg>')

def fio_continuo(spec, i, total, c):
    """Fio verde-água único que percorre TODOS os slides (ondulando), com nó na divisa: dá continuidade."""
    f = spec.get("fio")
    if not f:
        return ""
    import math
    y0, amp, per = f.get("y", 470), f.get("amp", 14), f.get("periodo", 280)
    cor = f.get("cor", B if c["mode"] != "light" else BD)
    pts = [(x, y0 + amp * math.sin(x / per * 2 * math.pi)) for x in range(i * 420 - 30, (i + 1) * 420 + 31, 10)]
    d = "M" + " L".join(f"{x - i*420:.0f},{y:.1f}" for x, y in pts)
    if f.get("duplo"):
        pts2 = [(x, y0 + amp * math.sin(x / per * 2 * math.pi + math.pi)) for x in range(i * 420 - 30, (i + 1) * 420 + 31, 10)]
        d2 = "M" + " L".join(f"{x - i*420:.0f},{y:.1f}" for x, y in pts2)
        extra_path = f'<path d="{d2}" fill="none" stroke="{cor}" stroke-width="{f.get("espessura", 2.4)*.8}" stroke-linecap="round" opacity=".4"/>'
    else:
        extra_path = ""
    nos = ""
    for k in (i, i + 1):
        if 0 < k < total:
            x = k * 420 - i * 420; y = y0 + amp * math.sin(k * 420 / per * 2 * math.pi)
            nos += f'<circle cx="{x}" cy="{y:.1f}" r="7" fill="{cor}" opacity=".28"/><circle cx="{x}" cy="{y:.1f}" r="3.5" fill="{cor}"/>'
    return (f'<svg style="position:absolute;left:0;top:0;z-index:3;pointer-events:none" width="420" height="525" viewBox="0 0 420 525">'
            f'{extra_path}<path d="{d}" fill="none" stroke="{cor}" stroke-width="{f.get("espessura", 2.4)}" stroke-linecap="round" opacity=".8"/>{nos}</svg>')

def modelo_inset(m, c):
    """Modelo 3D menor, como ilustração de apoio em qualquer slide (m: ilustracao, x, y, escala, w, h)."""
    mod = importlib.import_module("ilustracoes." + m["ilustracao"])
    bgc = c.get("base", LIGHT_BG)
    w, h = m.get("w", 220), m.get("h", 220)
    return (f'<div style="position:absolute;left:{m.get("x", 200)}px;top:{m.get("y", 40)}px;width:{w}px;height:{h}px;overflow:hidden;z-index:3;pointer-events:none;'
            f'-webkit-mask-image:radial-gradient(closest-side,#000 62%,transparent 100%);mask-image:radial-gradient(closest-side,#000 62%,transparent 100%);">'
            f'<div style="position:absolute;left:{m.get("ox", 0)}px;top:{m.get("oy", 0)}px;width:420px;height:525px;transform:scale({m.get("escala", .6)});transform-origin:0 0;">{mod.cover_svg(B, BD, bgc)}</div></div>')


def _mesclar(h1, h2, t=.5):
    a = [int(h1[k:k+2], 16) for k in (1, 3, 5)]; b = [int(h2[k:k+2], 16) for k in (1, 3, 5)]
    m = [a[k] + (b[k] - a[k]) * t for k in range(3)]
    alvo = (0x2B, 0x7E, 0x73)                       # tinge o tom intermediário de verde-água (evita cinza sujo)
    return "#%02x%02x%02x" % tuple(round(m[k] + (alvo[k] - m[k]) * .35) for k in range(3))

def costura_bordas(bases, i):
    """Faixas nas bordas: a direita do slide i e a esquerda do i+1 convergem para a mesma cor intermediária,
    então ao arrastar o fundo parece contínuo."""
    out = ""
    larg = 56
    if i < len(bases) - 1:
        m = _mesclar(bases[i], bases[i + 1])
        out += f'<div style="position:absolute;top:0;bottom:0;right:0;width:{larg}px;background:linear-gradient(to right,rgba(0,0,0,0),{m});z-index:1;pointer-events:none;"></div>'
    if i > 0:
        m = _mesclar(bases[i - 1], bases[i])
        out += f'<div style="position:absolute;top:0;bottom:0;left:0;width:{larg}px;background:linear-gradient(to left,rgba(0,0,0,0),{m});z-index:1;pointer-events:none;"></div>'
    return out

# ---------------- Componentes fixos ----------------
def progress_bar(i, total, c, fill=None):
    pct = (i + 1) / total * 100
    return (f'<div style="position:absolute;bottom:0;left:0;right:0;padding:16px 28px 20px;z-index:10;display:flex;align-items:center;gap:10px;">'
            f'<div style="flex:1;height:3px;background:{c["track"]};border-radius:2px;overflow:hidden;"><div style="height:100%;width:{pct}%;background:{fill or B};border-radius:2px;"></div></div>'
            f'<span style="font-size:11px;color:{c["count"]};font-weight:500;">{i+1}/{total}</span></div>')

def swipe_arrow(c):
    return (f'<div style="position:absolute;right:0;top:0;bottom:0;width:48px;z-index:9;display:flex;align-items:center;justify-content:center;background:linear-gradient(to right,transparent,{c["arrow_bg"]});">'
            f'<svg width="24" height="24" viewBox="0 0 24 24" fill="none"><path d="M9 6l6 6-6 6" stroke="{c["arrow"]}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')

def top_bar(c, tag, solid=False, show_handle=True):
    pill = f"background:{INK};color:#fff;" if solid else c["pill"]
    handle = (f'<span style="display:flex;align-items:center;gap:8px;"><img src="{AVATAR}" style="width:26px;height:26px;border-radius:50%;object-fit:cover;border:1.5px solid {"#fff" if c["mode"]=="teal" else B};"/>'
              f'<span style="font-size:11px;font-weight:600;color:{c["handle"]};letter-spacing:.2px;">{HANDLE}</span></span>') if show_handle else "<span></span>"
    tag_html = f'<span style="font-size:8.5px;font-weight:700;letter-spacing:1.4px;padding:4px 9px;border-radius:20px;{pill}">{tag}</span>' if tag else ""
    return f'<div style="position:absolute;top:20px;left:28px;right:28px;z-index:11;display:flex;align-items:center;justify-content:space-between;">{handle}{tag_html}</div>'

def label(text, c):
    if not text:
        return ""
    return (f'<div style="font-size:10px;font-weight:700;letter-spacing:3px;color:{c["accent"]};">{text}</div>'
            f'<div style="width:34px;height:2px;background:{c["accent"]};margin:8px 0 14px;border-radius:2px;"></div>')

def source(text, c):
    if not text:
        return ""
    return (f'<div style="display:flex;align-items:center;gap:8px;margin-top:14px;padding-top:12px;border-top:1px solid {c["line"]};">{icon("livro", c["accent"])}'
            f'<span style="font-size:10.5px;color:{c["muted"]};">{text}</span></div>')

def signature(c):
    return (f'<div style="display:flex;align-items:center;gap:12px;margin-top:18px;"><div style="flex:1;height:1px;background:{c["line"]}"></div>'
            f'<span style="font-size:9px;font-weight:700;letter-spacing:3px;color:{c["muted"]}">LUCAS LINO</span><div style="flex:1;height:1px;background:{c["line"]}"></div></div>')

DISPOSICAO = {"base": "flex-end", "topo": "flex-start", "centro": "center"}
_ALINHAR = {"v": "base", "centro_texto": False}
def body_wrap(inner):
    v = DISPOSICAO.get(_ALINHAR["v"], "flex-end")
    top_pad = "72px" if v == "flex-start" else "0"
    if _ALINHAR.get("reservar"):
        v, top_pad = "flex-start", f"{_ALINHAR['reservar']}px"
    ta = "text-align:center;align-items:center;" if _ALINHAR["centro_texto"] else ""
    return f'<div style="position:absolute;inset:0;z-index:5;padding:{top_pad} 48px 60px 36px;display:flex;flex-direction:column;justify-content:{v};{ta}">{inner}</div>'

def h2(text, c, size=27, mb=0):
    return f'<h2 style="font-size:{size}px;line-height:1.12;font-weight:700;letter-spacing:-0.5px;color:{c["title"]};margin-bottom:{mb}px;">{md(text, c)}</h2>'

def para(text, c, mt=12):
    return f'<p style="font-size:13.5px;line-height:1.55;color:{c["text"]};margin-top:{mt}px;">{md_strong(text, c)}</p>' if text else ""

# ---------------- Tipos de slide ----------------
def s_capa(s, c):
    """Capa. Layouts: 'base' (manchete embaixo) ou 'topo' (manchete em cima, arte embaixo).
    Fundo segue o estilo: claro (padrão) ou escuro."""
    mod = importlib.import_module("ilustracoes." + s["ilustracao"])
    dark = c["mode"] != "light"
    bgc = c.get("base", DARK_BG if dark else LIGHT_BG)
    art = mod.cover_svg(B, BD, bgc)
    if s.get("escala_arte") or s.get("x_arte") or s.get("y_arte"):   # amplia/desloca a arte 3D (sangra para fora do quadro)
        art = (f'<div style="position:absolute;inset:0;transform:translate({s.get("x_arte", 0)}px,{s.get("y_arte", 0)}px) '
               f'scale({s.get("escala_arte", 1)});transform-origin:{s.get("origem_arte", "50% 30%")};">{art}</div>')
    layout = s.get("layout", "base")
    titulo = re.sub(r"==(.+?)==", lambda m: f'<span style="background:{B};color:{INK};padding:0 6px;border-radius:4px;-webkit-box-decoration-break:clone;box-decoration-break:clone;">{m.group(1)}</span>', s["titulo"])
    tcol = "#fff" if dark else INK
    sub_c = "rgba(255,255,255,0.65)" if dark else GRAY
    rgb = ",".join(str(int(bgc[k:k+2], 16)) for k in (1, 3, 5))
    if s.get("tipografia") == "impacto":
        h1 = f'<h1 style="font-family:{FONT_IMPACTO};font-size:{s.get("tamanho", 46)}px;line-height:1.14;font-weight:700;letter-spacing:-0.5px;color:{tcol};text-transform:uppercase;">{titulo}</h1>'
    elif s.get("tipografia") == "serifa":
        h1 = f'<h1 style="font-family:{FONT_SERIFA};font-size:{s.get("tamanho", 34)}px;line-height:1.08;font-weight:700;letter-spacing:-0.4px;color:{tcol};">{titulo}</h1>'
    else:
        h1 = f'<h1 style="font-size:{s.get("tamanho", 28)}px;line-height:1.1;font-weight:700;letter-spacing:-0.6px;color:{tcol};text-transform:uppercase;">{titulo}</h1>'
    titulo_html = (h1 +
                   f'<div style="width:34px;height:2px;background:{B if dark else BD};margin:12px 0 10px;border-radius:2px;"></div>'
                   f'<p style="font-size:12.5px;line-height:1.45;color:{sub_c};">{md_strong(s.get("subtitulo", ""), c)}</p>')
    marca = logo_img(LOGO_S_W if dark else LOGO_S, "position:absolute;right:30px;bottom:56px;width:30px;opacity:.55;z-index:6") if s.get("marca", True) else ""
    if layout == "topo":
        return (f'<div style="position:absolute;inset:0;transform:translateY({s.get("deslocamento_arte", 120)}px)">{art}</div>' + top_bar(c, s.get("tag", "")) +
                f'<div style="position:absolute;left:0;right:0;top:0;height:{s.get("altura_degrade", 270)}px;background:linear-gradient(to bottom,{bgc} 58%,rgba({rgb},0));"></div>'
                f'<div style="position:absolute;left:0;right:0;bottom:0;height:70px;background:linear-gradient(to top,{bgc},rgba({rgb},0));"></div>'
                f'<div style="position:absolute;left:36px;right:48px;top:66px;">{titulo_html}</div>' + marca)
    return (art + top_bar(c, s.get("tag", "")) +
            f'<div style="position:absolute;left:0;right:0;bottom:0;height:250px;background:linear-gradient(to top,{bgc} 62%,rgba({rgb},0));"></div>'
            f'<div style="position:absolute;left:36px;right:48px;bottom:54px;">{titulo_html}</div>' + marca)

def s_mito(s, c):
    pills = "".join(f'<span style="font-size:11.5px;padding:6px 13px;border:1px solid {"rgba(0,0,0,0.12)" if c["mode"]=="light" else "rgba(255,255,255,0.18)"};border-radius:20px;color:{c["muted"]};text-decoration:line-through;">{p}</span>' for p in s.get("riscados", []))
    box = (f'<div style="display:flex;align-items:center;gap:14px;padding:14px 16px;border:1.5px solid {c["accent2"] if c["mode"]=="teal" else B};border-radius:14px;background:{c["box_bg"] if c["mode"]!="dark" else "transparent"};">'
           f'<div style="width:34px;height:34px;border-radius:50%;background:{c["icon_bg"]};display:flex;align-items:center;justify-content:center;flex-shrink:0">{icon(s.get("icone","lampada"), c["accent"])}</div>'
           f'<p style="font-size:13.5px;line-height:1.4;color:{c["strong"]};">{md(s.get("caixa",""), c)}</p></div>') if s.get("caixa") else ""
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + h2(s["titulo"], c, 28) +
        (f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 22px;">{pills}</div>' if pills else para(s.get("texto"), c) + '<div style="height:18px"></div>') +
        box + signature(c))

def s_evidencia(s, c):
    big = (f'<div style="display:flex;align-items:flex-end;gap:12px;margin-bottom:10px;">'
           f'<span style="font-size:76px;line-height:.85;font-weight:700;letter-spacing:-3px;color:{"#fff" if c["mode"]=="teal" else B};">{s["numero"]}</span>'
           f'<span style="font-size:12px;line-height:1.3;color:{c["text"]};padding-bottom:4px;">{s.get("legenda_numero","")}</span></div>') if s.get("numero") else ""
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + big + h2(s["titulo"], c, 26) + para(s.get("texto"), c) + source(s.get("fonte"), c))

def s_destaque(s, c):
    box = (f'<div style="margin-top:18px;padding:15px 16px;background:{c["box_bg"]};border:1px solid {c["box_border"]};border-radius:14px;">'
           f'<p style="font-size:10px;font-weight:700;letter-spacing:2px;color:{c["accent"]};margin-bottom:6px;">{s.get("caixa_rotulo","")}</p>'
           f'<p style="font-size:13.5px;line-height:1.45;color:{c["strong"]};">{md(s.get("caixa",""), c)}</p></div>') if s.get("caixa") else ""
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + h2(s["titulo"], c, 27) + para(s.get("texto"), c) + box + source(s.get("fonte"), c))

def s_lista(s, c):
    rows = "".join(f'<div style="display:flex;align-items:flex-start;gap:14px;padding:11px 0;border-bottom:1px solid {c["line"]};">'
                   f'<div style="width:32px;height:32px;border-radius:50%;border:1.5px solid {"#fff" if c["mode"]=="teal" else B};display:flex;align-items:center;justify-content:center;flex-shrink:0">{icon(it.get("icone","check"), c["accent"])}</div>'
                   f'<div><div style="font-size:14px;font-weight:700;color:{c["strong"]};line-height:1.25">{it["titulo"]}</div>'
                   f'<div style="font-size:12px;color:{c["text"]};line-height:1.4;margin-top:2px">{it.get("texto","")}</div></div></div>' for it in s["itens"])
    return top_bar(c, s.get("tag", "")) + body_wrap(label(s.get("rotulo"), c) + h2(s["titulo"], c, 26, 8) + rows)

def s_passos(s, c):
    rows = "".join(f'<div style="display:flex;align-items:flex-start;gap:14px;padding:10px 0;border-bottom:1px solid {c["line"]};">'
                   f'<span style="font-size:24px;font-weight:300;color:{"#fff" if c["mode"]=="teal" else B};min-width:32px;line-height:1;">{k+1:02d}</span>'
                   f'<div><div style="font-size:14px;font-weight:700;color:{c["strong"]};line-height:1.25">{it["titulo"]}</div>'
                   f'<div style="font-size:12px;color:{c["text"]};line-height:1.4;margin-top:2px">{it.get("texto","")}</div></div></div>' for k, it in enumerate(s["itens"]))
    return top_bar(c, s.get("tag", "")) + body_wrap(label(s.get("rotulo"), c) + h2(s["titulo"], c, 28, 8) + rows)

def s_cta(s, c):
    titulo = re.sub(r"\*\*(.+?)\*\*", lambda m: f'<span style="color:{DARK_BG}">{m.group(1)}</span>', s["titulo"])
    return (top_bar(c, s.get("tag", "AGORA"), solid=True, show_handle=False) +
            logo_img(LOGO_S_W, "position:absolute;right:-70px;top:60px;width:300px;opacity:.08;") +
            '<div style="position:absolute;inset:0;padding:0 40px 60px 36px;display:flex;flex-direction:column;justify-content:center;">'
            f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:26px;"><img src="{AVATAR}" style="width:44px;height:44px;border-radius:50%;object-fit:cover;border:2px solid #fff;"/>'
            f'<div><div style="font-size:13px;font-weight:700;letter-spacing:.5px;color:#fff">{NOME}</div><div style="font-size:11px;color:rgba(255,255,255,0.75)">{HANDLE}</div></div></div>'
            f'<h2 style="font-size:30px;line-height:1.1;font-weight:700;letter-spacing:-0.6px;color:#fff;">{titulo}</h2>'
            f'<p style="font-size:13.5px;line-height:1.5;color:rgba(255,255,255,0.8);margin:14px 0 22px;">{s.get("texto","")}</p>'
            f'<div><span style="display:inline-flex;align-items:center;gap:8px;padding:12px 24px;background:{LIGHT_BG};color:{BD};font-weight:700;font-size:13px;letter-spacing:1px;border-radius:28px;">'
            f'<svg width="14" height="14" viewBox="0 0 24 24" fill="{BD}"><path d="M6 3h12v18l-6-4-6 4z"/></svg>{s.get("botao","SALVAR ESTE POST")}</span></div>'
            f'<p style="font-size:9.5px;line-height:1.5;color:rgba(255,255,255,0.55);margin-top:26px;">{("Referências: " + s["referencias"]) if s.get("referencias") else ""}</p>'
            + logo_img(LOGO_H_W, "width:120px;opacity:.9;margin-top:16px;") + '</div>')


# ---------------- Tipos de slide extras (disposições de texto diferentes) ----------------
_IG = {
    "curtir": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8z"/>',
    "comentar": '<path d="M21 12a8 8 0 0 1-11.8 7L3 21l2-6A8 8 0 1 1 21 12z"/>',
    "enviar": '<path d="M22 2L11 13M22 2l-7 20-4-9-9-4z"/>',
    "salvar": '<path d="M6 3h12v18l-6-4-6 4z"/>',
}
def _ig(nome, cor, size=17):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{cor}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{_IG[nome]}</svg>')

def _check_mao(cor):
    """Visto desenhado à mão (traço irregular), para a ficha de avaliação."""
    return (f'<svg width="20" height="18" viewBox="0 0 20 18" style="position:absolute;left:1px;top:-4px"><path d="M2.5 9.5 C4 11, 5.5 13, 7.2 15.2 C9.5 10.5, 13 5.5, 18.5 1.8" '
            f'fill="none" stroke="{cor}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')

def s_convite(s, c):
    """CTA final de avaliação: 'ficha de avaliação' em papel com checklist marcado à mão, carimbo circular
    com a logo, palavra-chave para o direct, ícones do Instagram e selo de salvar. Fecha o loop aberto pelos ganchos."""
    titulo = re.sub(r"\*\*(.+?)\*\*", lambda m: f'<span style="color:#0E2422">{m.group(1)}</span>', s["titulo"])
    itens = ""
    for it in s["itens"]:
        itens += (f'<div style="display:flex;gap:10px;align-items:flex-start;padding:7px 0;border-bottom:1px dashed #CFDDDA;">'
                  f'<div style="position:relative;width:16px;height:16px;border:1.6px solid #9FB3AF;border-radius:4px;flex:none;margin-top:1px">{_check_mao(BD)}</div>'
                  f'<div style="font-size:12px;line-height:1.3;color:{INK};font-weight:500">{md(it, pal(True))}</div></div>')
    carimbo = (f'<svg width="92" height="92" viewBox="0 0 92 92" style="position:absolute;right:-14px;top:-30px;transform:rotate(-14deg);opacity:.92">'
               f'<defs><path id="circC" d="M46,46 m-33,0 a33,33 0 1,1 66,0 a33,33 0 1,1 -66,0"/></defs>'
               f'<circle cx="46" cy="46" r="43" fill="rgba(242,246,245,.92)" stroke="{BD}" stroke-width="2"/><circle cx="46" cy="46" r="24" fill="none" stroke="{BD}" stroke-width="1.2" stroke-dasharray="2 3"/>'
               f'<text font-family="Poppins" font-size="8.4" font-weight="700" letter-spacing="1.5" fill="{BD}"><textPath href="#circC">{s.get("carimbo", "LUCAS LINO · FISIOTERAPIA · ")}</textPath></text>'
               + (f'<image href="{LOGO_S}" x="32" y="32" width="28" height="28"/>' if LOGO_S else "") + '</svg>')
    perfur = "".join(f'<div style="width:9px;height:9px;border-radius:50%;background:#2E8C80;flex:none"></div>' for _ in range(14))
    ficha = (f'<div style="position:relative;margin-top:14px;background:{LIGHT_BG};border-radius:12px;padding:16px 18px 10px;transform:rotate(-1.6deg);'
             f'box-shadow:0 14px 30px rgba(5,30,27,.35),0 2px 6px rgba(5,30,27,.2);">'
             f'<div style="position:absolute;left:10px;right:10px;top:-4.5px;display:flex;justify-content:space-between">{perfur}</div>'
             f'<div style="display:flex;justify-content:space-between;align-items:baseline;">'
             f'<span style="font-size:9px;font-weight:700;letter-spacing:2.4px;color:{BD}">{s.get("ficha_titulo", "FICHA DE AVALIAÇÃO")}</span>'
             f'<span style="font-size:8.5px;letter-spacing:1px;color:{GRAY};margin-right:62px">{s.get("ficha_numero", "")}</span></div>'
             f'<div style="font-family:{FONT_SCRIPT};font-size:21px;color:{INK};margin:4px 0 2px;">Paciente: <span style="color:{BD}">{s.get("paciente", "você")}</span></div>'
             f'{itens}'
             f'<div style="display:flex;align-items:center;gap:6px;margin-top:9px;font-size:9.5px;color:{GRAY}">'
             f'<img src="{AVATAR}" style="width:20px;height:20px;border-radius:50%;object-fit:cover"/>'
             f'<span><b style="color:{INK}">{NOME}</b> · {s.get("credencial", "Fisioterapeuta")}</span></div>'
             f'{carimbo}</div>')
    palavra = (f'<div style="display:flex;align-items:center;gap:10px;margin-top:16px;">'
               f'<div style="width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.16);display:flex;align-items:center;justify-content:center;flex:none">{_ig("enviar", "#fff", 16)}</div>'
               f'<div style="font-size:12.5px;line-height:1.35;color:rgba(255,255,255,.9)">{s.get("instrucao_antes", "Me mande a palavra")} '
               f'<span style="font-family:{FONT_IMPACTO};font-size:17px;letter-spacing:1px;color:#0E2422;background:#fff;padding:1px 8px;border-radius:5px;">{s["palavra"]}</span> '
               f'{s.get("instrucao_depois", "no direct.")}</div></div>')
    acoes = (f'<div style="display:flex;align-items:center;gap:12px;margin-top:12px;">' + "".join(_ig(n, "rgba(255,255,255,.85)") for n in ("curtir", "comentar", "enviar")) +
             f'<span style="flex:1"></span><span style="display:inline-flex;align-items:center;gap:6px;padding:5px 11px;border:1.4px solid rgba(255,255,255,.7);border-radius:20px;'
             f'font-size:9px;font-weight:700;letter-spacing:1.2px;color:#fff">{_ig("salvar", "#fff", 12)}{s.get("selo", "SALVE PARA CONSULTAR DEPOIS")}</span></div>')
    refs = f'<p style="font-size:7.6px;line-height:1.4;color:rgba(255,255,255,0.55);margin-top:10px;">Referências: {s["referencias"]}</p>' if s.get("referencias") else ""
    return (top_bar(c, s.get("tag", "SUA VEZ"), solid=True) +
            logo_img(LOGO_S_W, "position:absolute;left:-90px;bottom:40px;width:300px;opacity:.06;") +
            f'<div style="position:absolute;inset:0;padding:62px 34px 46px 34px;display:flex;flex-direction:column;justify-content:center;">'
            f'<h2 style="font-family:{FONT_IMPACTO};font-size:{s.get("tamanho", 29)}px;line-height:1.05;font-weight:700;color:#fff;text-transform:uppercase;letter-spacing:-.2px">{titulo}</h2>'
            + ficha + palavra + acoes + refs + '</div>')

def gancho(texto, c):
    """Gancho de retenção: pílula vertical com frase manuscrita curta (até ~22 caracteres) na coluna da seta,
    puxando para o próximo slide (abre um "loop" que só fecha mais adiante)."""
    cor = c["accent"] if c["mode"] != "teal" else "#fff"
    fundo = "rgba(43,126,115,0.12)" if c["mode"] == "light" else "rgba(108,195,183,0.16)"
    return (f'<div style="position:absolute;right:10px;top:292px;z-index:9;writing-mode:vertical-rl;font-family:{FONT_SCRIPT};font-weight:700;'
            f'font-size:18px;line-height:1;color:{cor};background:{fundo};border:1px solid {cor}40;border-radius:16px;padding:10px 4px;'
            f'white-space:nowrap;max-height:184px;overflow:hidden;">{texto} ↓</div>')

def _xicon(color):
    return f'<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>'
def _vicon(color):
    return f'<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"/></svg>'

def s_comparacao(s, c):
    """Duas colunas lado a lado: mito (terracota) x ciência (verde-água)."""
    def col(lado, cor, ic, fundo):
        itens = "".join(f'<div style="display:flex;gap:8px;align-items:flex-start;padding:8px 0;border-top:1px solid {c["line"]};">'
                        f'<span style="margin-top:3px;flex-shrink:0">{ic(cor)}</span><span style="font-size:12px;line-height:1.35;color:{c["strong"]}">{md(t, c)}</span></div>'
                        for t in lado["itens"])
        return (f'<div style="flex:1;padding:14px 12px;border-radius:14px;background:{fundo};">'
                f'<div style="font-size:9.5px;font-weight:700;letter-spacing:2px;color:{cor};margin-bottom:8px;">{lado["rotulo"]}</div>{itens}</div>')
        
    esq = col(s["esquerda"], CORAL, _xicon, "rgba(107,119,117,0.12)")
    dir_ = col(s["direita"], BD if c["mode"] == "light" else B, _vicon, "rgba(108,195,183,0.14)")
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + h2(s["titulo"], c, 25, 16) +
        f'<div style="display:flex;gap:10px;text-align:left;">{esq}{dir_}</div>' + source(s.get("fonte"), c))

def s_grade(s, c):
    """Cartões 2x2 com ícone."""
    cards = "".join(f'<div style="padding:14px 12px;border-radius:14px;background:{c["box_bg"]};border:1px solid {c["box_border"]};text-align:left;">'
                    f'<div style="width:30px;height:30px;border-radius:9px;background:{c["icon_bg"]};display:flex;align-items:center;justify-content:center;margin-bottom:10px;">{icon(it.get("icone","check"), c["accent"] if c["mode"]!="teal" else "#fff", 16)}</div>'
                    f'<div style="font-size:13px;font-weight:700;color:{c["strong"]};line-height:1.25">{it["titulo"]}</div>'
                    f'<div style="font-size:11px;color:{c["text"]};line-height:1.4;margin-top:4px">{it.get("texto","")}</div></div>' for it in s["itens"])
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + h2(s["titulo"], c, 25, 14) +
        f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">{cards}</div>' + source(s.get("fonte"), c))

def s_linha_do_tempo(s, c):
    g = bool(s.get("preencher"))   # preencher: tipografia maior, para o conteúdo ocupar o espaço sem buracos
    """Linha do tempo vertical (fases, semanas, progressão)."""
    lc = B if c["mode"] != "teal" else "#fff"
    rows = "".join(f'<div style="display:flex;gap:14px;position:relative;padding-bottom:14px;">'
                   f'<div style="display:flex;flex-direction:column;align-items:center;flex-shrink:0;width:14px;">'
                   f'<div style="width:12px;height:12px;border-radius:50%;background:{lc};box-shadow:0 0 0 4px rgba(108,195,183,0.2);margin-top:3px"></div>'
                   + (f'<div style="flex:1;width:2px;background:{c["line"]};margin-top:4px"></div>' if k < len(s["itens"]) - 1 else "") +
                   f'</div><div style="text-align:left"><div style="font-size:{11 if g else 9.5}px;font-weight:700;letter-spacing:2px;color:{c["accent"]}">{it.get("marco","")}</div>'
                   f'<div style="font-size:{20 if g else 14}px;font-weight:700;color:{c["strong"]};line-height:1.2;margin-top:3px">{it["titulo"]}</div>'
                   f'<div style="font-size:{14 if g else 11.5}px;color:{c["text"]};line-height:1.4;margin-top:3px">{md(it.get("texto",""), c)}</div></div></div>'
                   for k, it in enumerate(s["itens"]))
    if s.get("preencher"):
        rows = f'<div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;width:100%;padding-bottom:4px;">{rows}</div>'
    return top_bar(c, s.get("tag", "")) + body_wrap(label(s.get("rotulo"), c) + h2(s["titulo"], c, 25, 16) + rows
                                                    + para(s.get("texto"), c, 8) + source(s.get("fonte_ref") or s.get("fonte"), c))

def s_citacao(s, c):
    """Frase de impacto grande entre aspas, com a fonte embaixo."""
    q = B if c["mode"] != "teal" else "#fff"
    return top_bar(c, s.get("tag", "")) + body_wrap(
        f'<div style="font-size:90px;line-height:.6;font-weight:700;color:{q};opacity:.9;height:44px">&ldquo;</div>'
        f'<p style="font-size:24px;line-height:1.25;font-weight:500;letter-spacing:-0.3px;color:{c["title"]};">{md(s["frase"], c)}</p>'
        f'<div style="display:flex;align-items:center;gap:10px;margin-top:18px;"><div style="width:26px;height:2px;background:{q}"></div>'
        f'<span style="font-size:11px;color:{c["muted"]}">{s.get("fonte","")}</span></div>')

def _fonte_css(fonte, tamanho):
    if fonte == "impacto":
        return f"font-family:{FONT_IMPACTO};font-size:{tamanho}px;line-height:.98;font-weight:700;letter-spacing:-0.5px;"
    if fonte == "serifa":
        return f"font-family:{FONT_SERIFA};font-size:{tamanho}px;line-height:1.06;font-weight:700;letter-spacing:-0.6px;"
    return f"font-size:{tamanho}px;line-height:1.02;font-weight:700;letter-spacing:-1.2px;"

def s_manchete(s, c):
    """Só tipografia: uma afirmação enorme. Bom para virada de narrativa."""
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) +
        f'<h2 style="{_fonte_css(s.get("tipografia"), s.get("tamanho", 40))}color:{c["title"]};text-transform:{"uppercase" if (s.get("caixa_alta") or s.get("tipografia") == "impacto") else "none"};">{md(s["titulo"], c)}</h2>'
        + para(s.get("texto"), c, 16) + source(s.get("fonte"), c))

def s_dado(s, c):
    """Número gigante centralizado dentro de um anel, com a frase e a fonte."""
    rc = B if c["mode"] != "teal" else "#fff"
    pct = max(0, min(100, float(s.get("anel", 0))))
    circ = 2 * 3.14159 * 70
    ring = (f'<svg width="170" height="170" viewBox="0 0 170 170" style="position:absolute;inset:0"><circle cx="85" cy="85" r="70" fill="none" stroke="{c["line"]}" stroke-width="8"/>'
            f'<circle cx="85" cy="85" r="70" fill="none" stroke="{rc}" stroke-width="8" stroke-linecap="round" stroke-dasharray="{circ*pct/100:.1f} {circ:.1f}" transform="rotate(-90 85 85)"/></svg>') if pct else ""
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) +
        f'<div style="position:relative;width:170px;height:170px;display:flex;align-items:center;justify-content:center;margin:4px auto 14px;">{ring}'
        f'<div style="text-align:center"><div style="font-size:52px;font-weight:700;letter-spacing:-2px;line-height:1;color:{c["title"]}">{s["numero"]}</div>'
        f'<div style="font-size:11px;color:{c["text"]};margin-top:4px">{s.get("unidade","")}</div></div></div>'
        + h2(s["titulo"], c, 22) + para(s.get("texto"), c) + source(s.get("fonte"), c))

def s_barras(s, c):
    """Barras horizontais comparando grupos (ex.: prevalência). Cada item: rotulo, valor (número),
    texto (como o número aparece) e cor: 'verde' (destaque), 'coral' (alerta) ou 'neutro'."""
    mx = max(float(it["valor"]) for it in s["itens"])
    cores = {"verde": B if c["mode"] != "teal" else "#fff", "coral": CORAL,
             "neutro": "rgba(255,255,255,0.35)" if c["mode"] != "light" else "rgba(17,23,24,0.25)"}
    rows = ""
    for it in s["itens"]:
        cor = cores.get(it.get("cor", "neutro"), cores["neutro"])
        pct = float(it["valor"]) / mx * 100
        rows += (f'<div style="margin-bottom:14px;text-align:left">'
                 f'<div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:6px;">'
                 f'<span style="font-size:12.5px;font-weight:600;color:{c["strong"]}">{it["rotulo"]}</span>'
                 f'<span style="font-size:22px;font-weight:700;letter-spacing:-0.5px;color:{cor}">{it.get("texto", it["valor"])}</span></div>'
                 f'<div style="height:12px;border-radius:6px;background:{c["line"]};overflow:hidden">'
                 f'<div style="height:100%;width:{pct:.1f}%;border-radius:6px;background:{cor}"></div></div></div>')
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + h2(s["titulo"], c, 24, 18) + rows + para(s.get("texto"), c, 2) + source(s.get("fonte"), c))


def s_cartoes(s, c):
    """Cartões translúcidos (vidro) empilhados, cada um com ícone de check/ícone e texto curto."""
    cards = ""
    for k, it in enumerate(s["itens"]):
        ic = it.get("icone", "check")
        cards += painel_vidro(
            f'<div style="display:flex;align-items:center;gap:14px;"><div style="width:34px;height:34px;border-radius:50%;background:{c["icon_bg"]};display:flex;align-items:center;justify-content:center;flex:none;">{icon(ic, c["accent"], 18)}</div>'
            f'<div><div style="font-size:14px;font-weight:700;color:{c["title"]};line-height:1.2;">{md(it["titulo"], c)}</div>'
            + (f'<div style="font-size:11.5px;color:{c["text"]};margin-top:3px;line-height:1.4;">{md_strong(it["texto"], c)}</div>' if it.get("texto") else "") + '</div>'
            + (f'<div style="margin-left:auto;text-align:right;flex:none;"><div style="font-family:{FONT_IMPACTO};font-size:24px;line-height:1;color:{c["accent"]};">{it["chip"]}</div>'
               f'<div style="font-size:8.5px;letter-spacing:1px;color:{c["muted"]};margin-top:2px;">{it.get("chip_texto","")}</div></div>' if it.get("chip") else "") + '</div>',
            c, ("flex:1;display:flex;flex-direction:column;justify-content:center;width:100%;" if s.get("preencher") else "margin-top:10px;width:100%;") + (f"margin-left:{(k%2)*14}px;" if s.get("escada", True) else ""))
    if s.get("preencher"):
        cards = f'<div style="flex:1;display:flex;flex-direction:column;gap:10px;margin-top:12px;width:100%;">{cards}</div>'
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + f'<h2 style="{_fonte_css(s.get("tipografia"), s.get("tamanho", 28))}color:{c["title"]};">{md(s["titulo"], c)}</h2>' + cards + source(s.get("fonte_ref"), c))

def s_numeros(s, c):
    """Faixa arredondada com 01 / 02 / 03 gigantes e translúcidos e uma frase curta em cada."""
    ghost = "rgba(255,255,255,0.14)" if c["mode"] != "light" else "rgba(43,126,115,0.16)"
    cols = ""
    for k, it in enumerate(s["itens"]):
        cols += (f'<div style="flex:1;position:relative;padding:34px 8px 8px;">'
                 f'<div style="position:absolute;left:0;top:-6px;font-family:{FONT_IMPACTO};font-weight:700;font-size:{96 if s.get("preencher") else 78}px;line-height:1;color:{ghost};">{k+1:02d}</div>'
                 f'<div style="position:relative;font-size:{16 if s.get("preencher") else 12.5}px;font-weight:700;color:{c["title"]};line-height:1.2;margin-top:{26 if s.get("preencher") else 0}px;">{md(it["titulo"], c)}</div>'
                 f'<div style="position:relative;font-size:{12.5 if s.get("preencher") else 10.5}px;color:{c["text"]};margin-top:6px;line-height:1.4;">{md_strong(it.get("texto",""), c)}</div></div>')
    if s.get("preencher"):
        linhas = ""
        for k, it in enumerate(s["itens"]):
            linhas += (f'<div style="flex:1;display:flex;align-items:center;gap:14px;{"border-top:1px solid " + c["line"] + ";" if k else ""}">'
                       f'<div style="font-family:{FONT_IMPACTO};font-weight:700;font-size:62px;line-height:1;color:{c["accent"]};opacity:.9;min-width:78px;">{k+1:02d}</div>'
                       f'<div style="text-align:left"><div style="font-size:17px;font-weight:700;color:{c["title"]};line-height:1.2;">{md(it["titulo"], c)}</div>'
                       f'<div style="font-size:12.5px;color:{c["text"]};margin-top:4px;line-height:1.4;">{md_strong(it.get("texto",""), c)}</div></div></div>')
        faixa = painel_vidro(f'<div style="display:flex;flex-direction:column;height:100%;">{linhas}</div>', c, "padding:6px 16px;margin-top:14px;flex:1;width:100%;")
    else:
        faixa = painel_vidro(f'<div style="display:flex;gap:6px;">{cols}</div>', c, "padding:14px 12px 12px;margin-top:20px;")
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + f'<h2 style="{_fonte_css(s.get("tipografia"), s.get("tamanho", 28))}color:{c["title"]};">{md(s["titulo"], c)}</h2>' + faixa + para(s.get("texto"), c, 14) + source(s.get("fonte_ref"), c))

def s_dialogo(s, c):
    """Duas falas: 'Paciente diz' (script, terracota) x 'A ciência diz' (verde-água). Tom de conversa."""
    a = (f'<div style="font-family:{FONT_SCRIPT};font-size:24px;color:{CORAL};line-height:1;">{s.get("quem_a", "O paciente diz")}</div>'
         f'<div style="font-family:{FONT_SERIFA};font-style:italic;font-size:21px;line-height:1.25;color:{c["title"]};margin-top:6px;">&ldquo;{md(s["fala_a"], c)}&rdquo;</div>')
    b = (f'<div style="font-family:{FONT_SCRIPT};font-size:24px;color:{c["accent"]};line-height:1;">{s.get("quem_b", "A ciência diz")}</div>'
         f'<div style="font-size:15px;line-height:1.4;color:{c["title"]};margin-top:6px;font-weight:500;">{md(s["fala_b"], c)}</div>')
    seta = f'<svg width="26" height="40" viewBox="0 0 26 40" style="margin:6px 0 6px 18px"><path d="M13 2 C 4 14, 22 22, 13 36 M6 29 L13 37 L21 30" fill="none" stroke="{c["accent"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    return top_bar(c, s.get("tag", "")) + body_wrap(a + seta + painel_vidro(b, c, "margin-top:2px;") + para(s.get("texto"), c, 14) + source(s.get("fonte_ref"), c))

def s_arte(s, c):
    """Anatomia 3D enorme que sangra para fora do quadro, com uma frase curta por cima/ao lado."""
    mod = importlib.import_module("ilustracoes." + s["ilustracao"])
    bgc = c.get("base", DARK_BG if c["mode"] != "light" else LIGHT_BG)
    art = mod.cover_svg(B, BD, bgc)
    esc, dx, dy = s.get("escala", 1.5), s.get("x", 0), s.get("y", 0)
    rgb = ",".join(str(int(bgc[k:k+2], 16)) for k in (1, 3, 5))
    fade = (f'<div style="position:absolute;left:0;right:0;bottom:0;height:230px;background:linear-gradient(to top,{bgc} 55%,rgba({rgb},0));z-index:4"></div>'
            if s.get("degrade_base", True) else "")
    if s.get("degrade_topo", True):   # mantém o @ e a etiqueta legíveis quando a arte sangra pelo topo
        fade += f'<div style="position:absolute;left:0;right:0;top:0;height:86px;background:linear-gradient(to bottom,rgba({rgb},.92) 30%,rgba({rgb},0));z-index:4"></div>'
    return (f'<div style="position:absolute;inset:0;transform:translate({dx}px,{dy}px) scale({esc});transform-origin:{s.get("origem","60% 35%")};">{art}</div>' + fade + top_bar(c, s.get("tag", "")) + body_wrap(
        f'<h2 style="{_fonte_css(s.get("tipografia"), s.get("tamanho", 30))}color:{c["title"]};{"text-transform:uppercase;" if s.get("tipografia")=="impacto" else ""}">{md(s["titulo"], c)}</h2>' + para(s.get("texto"), c, 10) + source(s.get("fonte_ref"), c)))


def s_mapa_mental(s, c):
    """Mapa mental: núcleo central (modelo 3D em esfera de vidro ou texto) com ramos curvos para 4 a 6 nós.
    Cada nó: titulo, texto curto e icone opcional. Ocupa a área abaixo de `reservar_topo`."""
    itens = s["itens"]; n = len(itens)
    H = s.get("altura", 290); W = 420 - 36 - 48
    cx, cy = W / 2, H / 2
    esq = [it for k, it in enumerate(itens) if k % 2 == 0]; dire = [it for k, it in enumerate(itens) if k % 2 == 1]
    cor = B if c["mode"] != "light" else BD
    nos, ramos = "", ""
    def lado(lst, xn, ancora):
        nonlocal nos, ramos
        m = len(lst)
        for j, it in enumerate(lst):
            yn = (j + .5) * H / m
            x1 = cx + (-46 if ancora == "e" else 46)
            c1 = cx + (-92 if ancora == "e" else 92)
            ramos += (f'<path d="M{x1:.0f},{cy:.0f} C{c1:.0f},{cy:.0f} {c1:.0f},{yn:.0f} {xn:.0f},{yn:.0f}" fill="none" stroke="{cor}" stroke-width="2" stroke-dasharray="1 0" opacity=".8"/>'
                      f'<circle cx="{xn:.0f}" cy="{yn:.0f}" r="4" fill="{cor}"/>')
            box = painel_vidro(
                f'<div style="display:flex;gap:8px;align-items:flex-start;">'
                f'<div style="width:24px;height:24px;border-radius:8px;background:{c["icon_bg"]};display:flex;align-items:center;justify-content:center;flex:none;">{icon(it.get("icone", "check"), c["accent"], 14)}</div>'
                f'<div><div style="font-size:12.5px;font-weight:700;color:{c["title"]};line-height:1.2;">{md(it["titulo"], c)}</div>'
                + (f'<div style="font-size:10.5px;color:{c["text"]};margin-top:2px;line-height:1.3;">{md_strong(it["texto"], c)}</div>' if it.get("texto") else "") + '</div></div>',
                c, "padding:8px 10px;border-radius:12px;")
            lx = 0 if ancora == "e" else W - 118
            nos += f'<div style="position:absolute;left:{lx:.0f}px;top:{yn:.0f}px;width:118px;transform:translateY(-50%);">{box}</div>'
    lado(esq, 118, "e"); lado(dire, W - 118, "d")
    # núcleo
    if s.get("centro_modelo"):
        m = s["centro_modelo"]
        mod = importlib.import_module("ilustracoes." + m["ilustracao"])
        bgc = c.get("base", LIGHT_BG)
        centro = (f'<div style="position:absolute;left:{cx-46:.0f}px;top:{cy-46:.0f}px;width:92px;height:92px;border-radius:50%;overflow:hidden;background:{bgc};box-shadow:0 8px 22px rgba(0,0,0,.25),0 0 0 3px {cor};">'
                  f'<div style="position:absolute;left:{m.get("ox", -20)}px;top:{m.get("oy", -20)}px;width:420px;height:525px;transform:scale({m.get("escala", .42)});transform-origin:0 0;">{mod.cover_svg(B, BD, bgc)}</div></div>'
                  f'<div style="position:absolute;left:{cx-48:.0f}px;top:{cy+30:.0f}px;width:96px;text-align:center;font-size:7.5px;font-weight:700;letter-spacing:1.2px;color:#fff;background:{BD};border-radius:10px;padding:4px 2px;box-shadow:0 3px 8px rgba(0,0,0,.25);">{s.get("centro","")}</div>')
    else:
        centro = (f'<div style="position:absolute;left:{cx-46:.0f}px;top:{cy-46:.0f}px;width:92px;height:92px;border-radius:50%;background:{cor};display:flex;align-items:center;justify-content:center;text-align:center;'
                  f'color:#fff;font-weight:700;font-size:13px;line-height:1.15;padding:10px;box-shadow:0 8px 22px rgba(0,0,0,.25);">{s.get("centro","")}</div>')
    mapa_svg = (f'<div style="position:relative;width:{W}px;height:{H}px;margin-top:10px;"><svg style="position:absolute;inset:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{ramos}</svg>{nos}{centro}</div>')
    return top_bar(c, s.get("tag", "")) + body_wrap(
        label(s.get("rotulo"), c) + f'<h2 style="{_fonte_css(s.get("tipografia"), s.get("tamanho", 24))}color:{c["title"]};">{md(s["titulo"], c)}</h2>' + mapa_svg + source(s.get("fonte_ref"), c))

# ---------------- Estilos (variar a cada post; a paleta é sempre a mesma) ----------------
ESTILOS = {
    "alternado": ["claro", "escuro"],            # claro/escuro intercalados (estilo do 1º post)
    "escuro":    ["escuro"],                     # tudo escuro, capa escura, números-fantasma
    "claro":     ["claro"],                      # tudo claro, barra lateral verde-água, números-fantasma
    "blocos":    ["claro", "verde", "escuro"],   # rodízio claro / bloco verde-água / escuro
    "verde":     ["escuro", "verde"],            # capa escura, intercala escuro e verde-água
    "areia":     ["areia", "marinho"],           # quente e frio: areia + azul-marinho, verde-água como acento
    "editorial": ["claro", "areia", "escuro"],   # revista: claro, areia, escuro
}
def modo_do_estilo(estilo, i):
    seq = ESTILOS.get(estilo, ESTILOS["alternado"])
    return seq[i % len(seq)]

def decor(estilo, i, c):
    out = ""
    if estilo in ("escuro", "claro", "verde") and i > 0:
        col = "rgba(255,255,255,0.05)" if c["mode"] != "light" else "rgba(43,126,115,0.07)"
        out += f'<div style="position:absolute;right:40px;top:44px;font-size:120px;font-weight:700;line-height:1;color:{col};letter-spacing:-4px;">{i+1:02d}</div>'
    if estilo == "claro" and i > 0:
        out += f'<div style="position:absolute;left:0;top:0;bottom:0;width:5px;background:linear-gradient({B},{BD});"></div>'
    if estilo == "blocos" and c["mode"] == "teal":
        out += logo_img(LOGO_S_W, "position:absolute;left:-50px;top:40px;width:240px;opacity:.06;")
    return out

TIPOS = dict(convite=s_convite, capa=s_capa, mito=s_mito, evidencia=s_evidencia, destaque=s_destaque, lista=s_lista, passos=s_passos, cta=s_cta,
             comparacao=s_comparacao, cartoes=s_cartoes, mapa_mental=s_mapa_mental, numeros=s_numeros, dialogo=s_dialogo, arte=s_arte, grade=s_grade, linha_do_tempo=s_linha_do_tempo, citacao=s_citacao, manchete=s_manchete, dado=s_dado, barras=s_barras)

def build_html(spec):
    slides = spec["slides"]
    total = len(slides)
    out = []
    _mapa = {"claro": True, "escuro": False, "verde": "teal", "areia": "areia", "marinho": "marinho"}
    bases = []
    for k, sk in enumerate(slides):
        if sk["tipo"] in ("cta", "convite"):
            bases.append("#2B7E73")
        else:
            bases.append(pal(_mapa[sk.get("fundo") or modo_do_estilo(spec.get("estilo", "alternado"), k)])["base"])
    for i, s in enumerate(slides):
        last = i == total - 1
        if s["tipo"] in ("cta", "convite"):
            bg = f"background:linear-gradient(165deg, #174F48 0%, {BD} 50%, #4FAEA1 100%);"
            c = pal(False)
            inner = (s_cta(s, c) if s["tipo"] == "cta" else grao(c, .8) + s_convite(s, c)) + progress_bar(i, total, c, "#fff")
        else:
            modo = s.get("fundo") or modo_do_estilo(spec.get("estilo", "alternado"), i)
            _ALINHAR["v"] = s.get("disposicao", "base")
            _ALINHAR["centro_texto"] = s.get("disposicao") == "centro"
            _ALINHAR["reservar"] = s.get("reservar_topo", 70 if s.get("preencher") else 0)
            c = pal({"claro": True, "escuro": False, "verde": "teal", "areia": "areia", "marinho": "marinho"}[modo])
            bg = c["bg"]
            extras = ""
            if s.get("grao", spec.get("textura", False)):
                extras += grao(c, s.get("grao_forca", 1.0) if isinstance(s.get("grao_forca"), (int, float)) else 1.0)
            if s.get("rasgado"):
                r = s["rasgado"]
                extras += papel_rasgado(r.get("lado", "base"), r.get("cor", CORAL), r.get("tamanho", 130), r.get("seed", i + 1), c)
            if s.get("palavra_fundo"):
                extras += palavra_fundo(**s["palavra_fundo"], c=c) if isinstance(s["palavra_fundo"], dict) else palavra_fundo(s["palavra_fundo"], c)
            extras += panoramica(spec, i, total, c)
            if s.get("modelo"):
                extras += modelo_inset(s["modelo"], c)
            extras += fio_continuo(spec, i, total, c)
            if spec.get("costura"):
                extras += costura_bordas(bases, i)
            if s.get("gancho") and not last:
                extras += gancho(s["gancho"], c)
            inner = (decor(spec.get("estilo", "alternado"), i, c) + extras + TIPOS[s["tipo"]](s, c) +
                     progress_bar(i, total, c, c["fill"] if c["mode"] == "teal" else None) + ("" if last else swipe_arrow(c)))
        out.append(f'<div class="slide" style="{bg}">{inner}</div>')
    css = FONTS + FONTS_EXTRA + """*{margin:0;padding:0;box-sizing:border-box}
body{background:#E9EEED;font-family:'Poppins',sans-serif;display:flex;justify-content:center;padding:24px 0;-webkit-font-smoothing:antialiased}
.ig-frame{width:420px;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 8px 30px rgba(0,0,0,.12)}
.ig-header{display:flex;align-items:center;gap:10px;padding:12px 14px}.ig-avatar{width:32px;height:32px;border-radius:50%;object-fit:cover}
.ig-handle{font-size:13px;font-weight:700;color:#111}.ig-sub{font-size:11px;color:#888}
.carousel-viewport{width:420px;aspect-ratio:4/5;overflow:hidden;position:relative;cursor:grab;touch-action:pan-y}
.carousel-track{display:flex;height:100%;transition:transform .35s ease}
.slide{width:420px;min-width:420px;height:525px;position:relative;overflow:hidden}
.ig-dots{display:flex;justify-content:center;gap:4px;padding:10px 0}.ig-dots span{width:6px;height:6px;border-radius:50%;background:#ccc}.ig-dots span.on{background:%B%}
.ig-actions{display:flex;gap:14px;padding:0 14px 6px}.ig-caption{font-size:12.5px;padding:0 14px 14px;color:#111;line-height:1.4;white-space:pre-line}
.ig-caption small{display:block;color:#999;font-size:10px;margin-top:6px;letter-spacing:.5px}""".replace("%B%", B)
    act = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    resumo = spec.get("legenda", "").split("\n")[0]
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{spec.get('titulo','Carrossel')}</title><style>{css}</style></head><body>
<div class="ig-frame"><div class="ig-header"><img class="ig-avatar" src="{AVATAR}"/><div><div class="ig-handle">{HANDLE[1:]}</div><div class="ig-sub">Fisioterapia | Biomecânica</div></div></div>
<div class="carousel-viewport" id="vp"><div class="carousel-track" id="tr">{''.join(out)}</div></div>
<div class="ig-dots" id="dots">{''.join('<span></span>' for _ in range(total))}</div>
<div class="ig-actions">{act}<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8z"/></svg>{act}<path d="M21 12a8 8 0 0 1-11.8 7L3 21l2-6A8 8 0 1 1 21 12z"/></svg>{act}<path d="M22 2L11 13M22 2l-7 20-4-9-9-4z"/></svg><span style="flex:1"></span>{act}<path d="M6 3h12v18l-6-4-6 4z"/></svg></div>
<div class="ig-caption"><b>{HANDLE[1:]}</b> {resumo}<small>HÁ 2 HORAS</small></div></div>
<script>
const tr=document.getElementById('tr'),vp=document.getElementById('vp'),dots=[...document.querySelectorAll('#dots span')];let i=0,sx=null;
function go(n){{i=Math.max(0,Math.min({total-1},n));tr.style.transform='translateX('+(-i*420)+'px)';dots.forEach((d,k)=>d.classList.toggle('on',k===i));}}
vp.addEventListener('pointerdown',e=>{{sx=e.clientX}});vp.addEventListener('pointerup',e=>{{if(sx===null)return;const dx=e.clientX-sx;if(Math.abs(dx)>30)go(i+(dx<0?1:-1));sx=null;}});
document.addEventListener('keydown',e=>{{if(e.key==='ArrowRight')go(i+1);if(e.key==='ArrowLeft')go(i-1);}});go(0);
</script></body></html>"""

async def export(html_path, out_dir, total):
    from playwright.async_api import async_playwright
    from PIL import Image
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page(viewport={"width": 420, "height": 525}, device_scale_factor=1080 / 420)
        await page.set_content(html_path.read_text(encoding="utf-8"), wait_until="networkidle")
        await page.wait_for_timeout(1500)
        await page.evaluate("""() => {
          document.querySelectorAll('.ig-header,.ig-dots,.ig-actions,.ig-caption').forEach(e=>e.style.display='none');
          document.querySelector('.ig-frame').style.cssText='width:420px;height:525px;max-width:none;border-radius:0;box-shadow:none;overflow:hidden;margin:0;';
          document.querySelector('.carousel-viewport').style.cssText='width:420px;height:525px;aspect-ratio:unset;overflow:hidden;cursor:default;';
          document.body.style.cssText='padding:0;margin:0;display:block;overflow:hidden;';}""")
        for i in range(total):
            await page.evaluate("(i)=>{const t=document.querySelector('.carousel-track');t.style.transition='none';t.style.transform='translateX('+(-i*420)+'px)';}", i)
            await page.wait_for_timeout(250)
            png = out_dir / f"slide_{i+1}.png"
            await page.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": 420, "height": 525})
            Image.open(png).convert("RGB").save(out_dir / f"slide_{i+1}.jpg", quality=93)
        await b.close()

if __name__ == "__main__":
    spec_path = Path(sys.argv[1]).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    html = build_html(spec)
    out = spec_path.parent
    (out / "carrossel.html").write_text(html, encoding="utf-8")
    asyncio.run(export(out / "carrossel.html", out, len(spec["slides"])))
    print(f"ok: {len(spec['slides'])} slides em {out}")
