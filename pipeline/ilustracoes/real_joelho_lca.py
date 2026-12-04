"""Modelo 3D real (HRA/HuBMAP 3D Reference Object Library, CC BY 4.0): Joelho direito em 3/4 com o ligamento cruzado anterior (LCA) em verde-água, meniscos, cartilagem e ligamentos colaterais
Gerado por pipeline/modelos3d/render_bp3d.py a partir de cenas/joelho_lca.json. Atribuição obrigatória na legenda."""
import base64
from pathlib import Path
_PNG = Path(__file__).resolve().parent / "reais" / "joelho_lca.png"

def cover_svg(B=None, BD=None, LIGHT_BG=None):
    d = base64.b64encode(_PNG.read_bytes()).decode()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 525" width="420" height="525">'
            f'<image href="data:image/png;base64,{d}" x="0" y="0" width="420" height="525"/></svg>')
