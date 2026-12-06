"""Modelo 3D real (BodyParts3D © DBCLS, CC BY 4.0): Hemisfério cerebral direito em vista lateral 3/4, giros em marfim e giro pós-central (córtex somatossensorial) e ínsula em verde-água; cerebelo e tronco encefálico.
Gerado por pipeline/modelos3d/render_bp3d.py a partir de cenas/cerebro_dor.json. Atribuição obrigatória na legenda."""
import base64
from pathlib import Path
_PNG = Path(__file__).resolve().parent / "reais" / "cerebro_dor.png"

def cover_svg(B=None, BD=None, LIGHT_BG=None):
    d = base64.b64encode(_PNG.read_bytes()).decode()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 525" width="420" height="525">'
            f'<image href="data:image/png;base64,{d}" x="0" y="0" width="420" height="525"/></svg>')
