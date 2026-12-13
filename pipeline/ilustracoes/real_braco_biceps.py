"""Modelo 3D real (BodyParts3D © DBCLS, CC BY 4.0): Braço direito em 3/4 anterior: úmero, rádio e ulna em marfim; bíceps (cabeças longa e curta) em verde-água; braquial em vermelho translúcido; tríceps bem transparente. Braço em diagonal.
Gerado por pipeline/modelos3d/render_bp3d.py a partir de cenas/braco_biceps.json. Atribuição obrigatória na legenda."""
import base64
from pathlib import Path
_PNG = Path(__file__).resolve().parent / "reais" / "braco_biceps.png"

def cover_svg(B=None, BD=None, LIGHT_BG=None):
    d = base64.b64encode(_PNG.read_bytes()).decode()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 525" width="420" height="525">'
            f'<image href="data:image/png;base64,{d}" x="0" y="0" width="420" height="525"/></svg>')
