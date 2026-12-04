#!/usr/bin/env python3
"""Renderiza uma cena com modelos anatômicos reais do BodyParts3D (CC BY-SA 2.1 JP, © DBCLS).
Uso: python3 pipeline/modelos3d/render_bp3d.py pipeline/modelos3d/cenas/<nome>.json
Gera pipeline/ilustracoes/reais/<nome>.png (1080x1350, fundo transparente) e o módulo
pipeline/ilustracoes/real_<nome>.py, usável como "ilustracao": "real_<nome>" nas specs."""
import asyncio, json, shutil, subprocess, sys, threading, urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
STL = AQUI / "stl"
TRABALHO = Path("/tmp/render_bp3d")
ESPELHO = "https://raw.githubusercontent.com/Kevin-Mattheus-Moerman/BodyParts3D/main/assets/BodyParts3D_data/stl/FMA{}.stl"
MATERIAIS = {
    "osso": "new THREE.MeshPhysicalMaterial({color:0xEDE6D6,roughness:.55,clearcoat:.25})",
    "alvo": "new THREE.MeshPhysicalMaterial({color:0x6CC3B7,roughness:.45,clearcoat:.35,emissive:0x2B7E73,emissiveIntensity:.18})",
    "musculo": "new THREE.MeshPhysicalMaterial({color:0xC98A84,roughness:.6,transparent:true,opacity:.55})",
    "ligamento": "new THREE.MeshPhysicalMaterial({color:0xDAD6CC,roughness:.5,clearcoat:.4})",
    "disco": "new THREE.MeshPhysicalMaterial({color:0xA6DDD5,roughness:.5,clearcoat:.3})",
    "fantasma": "new THREE.MeshPhysicalMaterial({color:0xEDE6D6,roughness:.6,transparent:true,opacity:.18})",
}

def baixar(fma):
    STL.mkdir(exist_ok=True)
    dest = STL / f"FMA{fma}.stl"
    if not dest.exists():
        with urllib.request.urlopen(ESPELHO.format(fma), timeout=120) as r, open(dest, "wb") as f:
            f.write(r.read())
    return dest

def pagina(c):
    mats = "\n".join(f"const M_{k}={v};" for k, v in MATERIAIS.items())
    partes = json.dumps([[p[0], p[1]] for p in c["partes"]])
    return f"""<!doctype html><html><body style="margin:0;background:transparent"><canvas id="c" width="1080" height="1350"></canvas>
<script type="importmap">{{"imports":{{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}}}}</script>
<script type="module">
import * as THREE from "three"; import {{ STLLoader }} from "three/addons/loaders/STLLoader.js";
const R=new THREE.WebGLRenderer({{canvas:document.getElementById("c"),alpha:true,antialias:true,preserveDrawingBuffer:true}});
R.setClearColor(0,0); R.outputColorSpace=THREE.SRGBColorSpace; R.toneMapping=THREE.ACESFilmicToneMapping;
const S=new THREE.Scene(), cam=new THREE.PerspectiveCamera({c.get("fov",24)},1080/1350,1,20000);
S.add(new THREE.HemisphereLight(0xffffff,0x1d3234,1.3));
const k=new THREE.DirectionalLight(0xffffff,2.6); k.position.set(-1,1.2,1.6); S.add(k);
const r=new THREE.DirectionalLight(0x9fe8dc,2.2); r.position.set(1.4,0.3,-1); S.add(r);
{mats}
const g=new THREE.Group(), L=new STLLoader();
await Promise.all({partes}.map(([id,papel])=>new Promise(res=>L.load(`stl/FMA${{id}}.stl`,geo=>{{geo.computeVertexNormals();g.add(new THREE.Mesh(geo,eval("M_"+papel)));res();}}))));
const box=new THREE.Box3().setFromObject(g), ctr=box.getCenter(new THREE.Vector3()), sz=box.getSize(new THREE.Vector3());
g.position.sub(ctr); const piv=new THREE.Group(); piv.add(g); S.add(piv);
piv.rotation.set({c.get("rot_x",-90)}*Math.PI/180,0,0); piv.rotateZ({c.get("rot_z",0)}*Math.PI/180); piv.rotateY({c.get("rot_y",0)}*Math.PI/180);
const d=Math.max(sz.x,sz.y,sz.z)*{c.get("zoom",2.4)}, fy=sz.z*{c.get("foco_y",0)}, fx=sz.x*{c.get("foco_x",0)};
cam.position.set(fx,fy,d); cam.lookAt(fx,fy,0); R.render(S,cam); window.PRONTO=true;
</script></body></html>"""

async def capturar(url, png):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        await pg.goto(url)
        await pg.wait_for_function("window.PRONTO===true", timeout=180000)
        await pg.screenshot(path=str(png), omit_background=True)
        await b.close()

MODULO = '''"""Modelo 3D real (BodyParts3D, © DBCLS, CC BY-SA 2.1 JP): {desc}
Gerado por pipeline/modelos3d/render_bp3d.py a partir de cenas/{nome}.json. Atribuição obrigatória na legenda."""
import base64
from pathlib import Path
_PNG = Path(__file__).resolve().parent / "reais" / "{nome}.png"

def cover_svg(B=None, BD=None, LIGHT_BG=None):
    d = base64.b64encode(_PNG.read_bytes()).decode()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 525" width="420" height="525">'
            f'<image href="data:image/png;base64,{{d}}" x="0" y="0" width="420" height="525"/></svg>')
'''

def main(cena):
    c = json.loads(Path(cena).read_text(encoding="utf-8"))
    TRABALHO.mkdir(exist_ok=True)
    if not (TRABALHO / "node_modules/three").exists():
        subprocess.run(["npm", "init", "-y"], cwd=TRABALHO, capture_output=True)
        subprocess.run(["npm", "i", "three@0.170.0", "--silent"], cwd=TRABALHO, check=True)
    (TRABALHO / "stl").mkdir(exist_ok=True)
    for fma, _ in c["partes"]:
        shutil.copy(baixar(fma), TRABALHO / "stl" / f"FMA{fma}.stl")
    (TRABALHO / "cena.html").write_text(pagina(c), encoding="utf-8")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(TRABALHO)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    png = RAIZ / "ilustracoes" / "reais" / f"{c['nome']}.png"
    png.parent.mkdir(exist_ok=True)
    try:
        asyncio.run(capturar(f"http://127.0.0.1:{srv.server_port}/cena.html", png))
    finally:
        srv.shutdown()
    (RAIZ / "ilustracoes" / f"real_{c['nome']}.py").write_text(
        MODULO.format(desc=c.get("descricao", ""), nome=c["nome"]), encoding="utf-8")
    print(f"ok: {png} e ilustracoes/real_{c['nome']}.py")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
