# Modelos 3D reais (BodyParts3D)

Os modelos anatômicos usados nos carrosséis vêm do **BodyParts3D** (o mesmo banco usado pelo editor de vídeo), espelhado em
https://github.com/Kevin-Mattheus-Moerman/BodyParts3D (arquivos `assets/BodyParts3D_data/stl/FMA<id>.stl`; nomes em `parts_list_e.txt`).

Licença: **"BodyParts3D, © The Database Center for Life Science, licensed under CC Attribution-Share Alike 2.1 Japan"**.
Toda postagem que usar um modelo daqui leva essa atribuição na legenda (linha "Modelos 3D: BodyParts3D © DBCLS, CC BY-SA 2.1 JP").
Referência: Mitsuhashi N et al. BodyParts3D: 3D structure database for anatomical concepts. Nucleic Acids Res. 2009;37:D782-5.

## Uso
1. Escreva `cenas/<nome>.json` (veja `cenas/joelho_quadriceps.json`): lista de partes com o código FMA e o papel
   (`osso`, `alvo` = verde-água, `musculo` = vermelho translúcido, `ligamento`, `disco`, `fantasma` = bem transparente),
   rotação, zoom e foco.
2. `python3 pipeline/modelos3d/render_bp3d.py pipeline/modelos3d/cenas/<nome>.json`
   - baixa os STL que faltam para `stl/` (cache), renderiza com three.js no Chromium (fundo transparente, 1080x1350)
     e grava `pipeline/ilustracoes/reais/<nome>.png` + o módulo `pipeline/ilustracoes/real_<nome>.py`.
3. Use `"ilustracao": "real_<nome>"` na spec, como qualquer outra ilustração (capa, `arte`, `modelo`, `panoramicas`).
4. Abra o PNG (Read) e ajuste rotação/zoom até a estrutura-alvo ficar clara. **Confira a orientação anatômica** (pedido do Lucas em 04/12/2026): a articulação tem de parecer natural, sem dar impressão de dobrar ao contrário. Na dúvida, renderize 4 a 6 valores de `rot_z` lado a lado e escolha. Referência do joelho: `rot_z` = 20 (vista anterior 3/4, perna estendida); -21,6 parecia hiperestendido e foi reprovado.
