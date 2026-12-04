#!/usr/bin/env python3
"""Renderiza uma cena com modelos anatômicos reais de bancos abertos:
- BodyParts3D (© DBCLS, CC BY 4.0 desde 27/02/2025): parte = código FMA (número), ex. [24474, "osso"];
- HRA / HuBMAP CCF 3D Reference Object Library (CC BY 4.0): parte = "hra:<arquivo>[#<nó>]",
  ex. ["hra:VH_M_Ligaments_Knee_R#anterior_cruciate", "alvo"] (arquivo de VH_Male/v1.2 ou
  "VH_Female/v1.2/<arquivo>"; o nó é um trecho do nome; sem nó entra o arquivo inteiro).
  Os GLB do HRA já vêm em pé (eixo Y): use "rot_x": 0 na cena.
Uso: python3 pipeline/modelos3d/render_bp3d.py pipeline/modelos3d/cenas/<nome>.json
Gera pipeline/ilustracoes/reais/<nome>.png (1080x1350, fundo transparente) e o módulo
pipeline/ilustracoes/real_<nome>.py, usável como "ilustracao": "real_<nome>" nas specs."""
import asyncio, json, shutil, subprocess, sys, threading, urllib.parse, urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
STL = AQUI / "stl"
TRABALHO = Path("/tmp/render_bp3d")
GLB = AQUI / "glb"
HRA = "https://raw.githubusercontent.com/hubmapconsortium/ccf-3d-reference-object-library/main/{}.glb"
ESPELHO = "https://raw.githubusercontent.com/Kevin-Mattheus-Moerman/BodyParts3D/main/assets/BodyParts3D_data/stl/FMA{}.stl"
MATERIAIS = {
    "osso": "new THREE.MeshPhysicalMaterial({color:0xEDE6D6,roughness:.55,clearcoat:.25})",
    "alvo": "new THREE.MeshPhysicalMaterial({color:0x6CC3B7,roughness:.45,clearcoat:.35,emissive:0x2B7E73,emissiveIntensity:.18})",
    "musculo": "new THREE.MeshPhysicalMaterial({color:0xC98A84,roughness:.6,transparent:true,opacity:.55})",
    "ligamento": "new THREE.MeshPhysicalMaterial({color:0xAEB9B7,roughness:.5,clearcoat:.4})",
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

def baixar_hra(arq):
    GLB.mkdir(exist_ok=True)
    caminho = arq if "/" in arq else f"VH_Male/v1.2/{arq}"
    dest = GLB / (caminho.replace("/", "__") + ".glb")
    if not dest.exists():
        url = HRA.format(urllib.parse.quote(caminho))
        with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
            f.write(r.read())
    return dest

def pagina(c):
    mats = "\n".join(f"const M_{k}={v};" for k, v in MATERIAIS.items())
    partes = json.dumps([[p[0], p[1]] for p in c["partes"]])
    return f"""<!doctype html><html><body style="margin:0;background:transparent"><canvas id="c" width="1080" height="1350"></canvas>
<script type="importmap">{{"imports":{{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}}}}</script>
<script type="module">
import * as THREE from "three"; import {{ STLLoader }} from "three/addons/loaders/STLLoader.js"; import {{ GLTFLoader }} from "three/addons/loaders/GLTFLoader.js";
const R=new THREE.WebGLRenderer({{canvas:document.getElementById("c"),alpha:true,antialias:true,preserveDrawingBuffer:true}});
R.setClearColor(0,0); R.outputColorSpace=THREE.SRGBColorSpace; R.toneMapping=THREE.ACESFilmicToneMapping;
const S=new THREE.Scene(), cam=new THREE.PerspectiveCamera({c.get("fov",24)},1080/1350,1,20000);
S.add(new THREE.HemisphereLight(0xffffff,0x1d3234,1.3));
const k=new THREE.DirectionalLight(0xffffff,2.6); k.position.set(-1,1.2,1.6); S.add(k);
const r=new THREE.DirectionalLight(0x9fe8dc,2.2); r.position.set(1.4,0.3,-1); S.add(r);
{mats}
const g=new THREE.Group(), L=new STLLoader();
const GL=new GLTFLoader(), nomeDe=o=>{{let n="";for(let x=o;x;x=x.parent)n+=" "+(x.name||"");return n.toLowerCase();}};
await Promise.all({partes}.map(([id,papel])=>new Promise(res=>{{
  if(typeof id==="number"){{L.load(`stl/FMA${{id}}.stl`,geo=>{{geo.computeVertexNormals();g.add(new THREE.Mesh(geo,eval("M_"+papel)));res();}});return;}}
  const [arq,no]=id.slice(4).split("#"); GL.load(`glb/${{arq.replaceAll("/","__")}}.glb`,gl=>{{
    gl.scene.updateMatrixWorld(true); const pegar=[];
    gl.scene.traverse(o=>{{if(o.isMesh&&(!no||nomeDe(o).includes(no.toLowerCase())))pegar.push(o);}});
    for(const o of pegar){{const m=new THREE.Mesh(o.geometry.clone().applyMatrix4(o.matrixWorld),eval("M_"+papel));m.geometry.computeVertexNormals();g.add(m);}}
    res();}});
}})));
const box=new THREE.Box3().setFromObject(g), ctr=box.getCenter(new THREE.Vector3()), sz=box.getSize(new THREE.Vector3());
g.position.sub(ctr); const piv=new THREE.Group(); piv.add(g); S.add(piv);
piv.rotation.set({c.get("rot_x",-90)}*Math.PI/180,0,0); piv.rotateZ({c.get("rot_z",0)}*Math.PI/180); piv.rotateY({c.get("rot_y",0)}*Math.PI/180);
const d=Math.max(sz.x,sz.y,sz.z)*{c.get("zoom",2.4)}, fy=sz.z*{c.get("foco_y",0)}, fx=sz.x*{c.get("foco_x",0)};
cam.near=d/200; cam.far=d*20; cam.updateProjectionMatrix(); cam.position.set(fx,fy,d); cam.lookAt(fx,fy,0); R.render(S,cam); window.PRONTO=true;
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

MODULO = '''"""Modelo 3D real ({fonte}): {desc}
Gerado por pipeline/modelos3d/render_bp3d.py a partir de cenas/{nome}.json. Atribuição obrigatória na legenda."""
import base64
from pathlib import Path
_PNG = Path(__file__).resolve().parent / "reais" / "{nome}.png"

def cover_svg(B=None, BD=None, LIGHT_BG=None):
    d = base64.b64encode(_PNG.read_bytes()).decode()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 525" width="420" height="525">'
            f'<image href="data:image/png;base64,{{d}}" x="0" y="0" width="420" height="525"/></svg>')
'''

def atribuicao(c):
    fontes = []
    if any(not isinstance(p[0], str) for p in c["partes"]):
        fontes.append("BodyParts3D © DBCLS")
    if any(isinstance(p[0], str) and p[0].startswith("hra:") for p in c["partes"]):
        fontes.append("HRA/HuBMAP 3D Reference Object Library")
    return ", ".join(fontes) + ", CC BY 4.0"

def main(cena):
    c = json.loads(Path(cena).read_text(encoding="utf-8"))
    TRABALHO.mkdir(exist_ok=True)
    if not (TRABALHO / "node_modules/three").exists():
        subprocess.run(["npm", "init", "-y"], cwd=TRABALHO, capture_output=True)
        subprocess.run(["npm", "i", "three@0.170.0", "--silent"], cwd=TRABALHO, check=True)
    (TRABALHO / "stl").mkdir(exist_ok=True)
    (TRABALHO / "glb").mkdir(exist_ok=True)
    for fma, _ in c["partes"]:
        if isinstance(fma, str) and fma.startswith("hra:"):
            arq = fma[4:].split("#")[0]
            shutil.copy(baixar_hra(arq), TRABALHO / "glb" / (arq.replace("/", "__") + ".glb"))
        else:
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
        MODULO.format(desc=c.get("descricao", ""), nome=c["nome"], fonte=atribuicao(c)), encoding="utf-8")
    print(f"ok: {png} e ilustracoes/real_{c['nome']}.py")
    print(f"legenda: Modelos 3D: {atribuicao(c)}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
