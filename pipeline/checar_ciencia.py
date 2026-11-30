#!/usr/bin/env python3
"""Trava de ciência: nenhum carrossel vai para aprovação ou publicação sem base em artigos.

Uso: python3 pipeline/checar_ciencia.py carrosseis/<pasta>
Sai com código 0 (ok) ou 1 (bloqueado), listando o que falta.

Regras (pedido do Lucas, 30/11/2026: "sempre utilizar conteúdos de artigos científicos"):
- fontes.md existe e tem pelo menos 2 artigos, cada um com PMID e DOI (artigo antigo sem DOI no PubMed:
  escrever "DOI não informado no registro do PubMed" + link do registro);
- fontes.md diz que as fontes foram confirmadas no PubMed;
- cada artigo tem anotado o que foi usado dele (linha "- ..." abaixo da referência);
- legenda.txt tem a seção "Referências" citando os artigos (sobrenome do 1º autor + ano);
- spec.json não tem texto marcado como pendente de fonte ("[FONTE?]", "TODO", "XX%").
A verificação de que os artigos existem é feita antes, nas ferramentas do PubMed;
este script garante que nada saia sem essa etapa registrada.
"""
import json, re, sys
from pathlib import Path

MIN_ARTIGOS = 2


def checar(pasta: Path):
    erros = []
    fontes = pasta / "fontes.md"
    legenda = pasta / "legenda.txt"
    spec = pasta / "spec.json"
    if not fontes.exists():
        return ["fontes.md não existe: pesquise no PubMed e registre PMID e DOI de cada artigo."]
    f = fontes.read_text(encoding="utf-8")
    if not re.search(r"pubmed", f, re.I):
        erros.append('fontes.md não registra que as fontes foram confirmadas no PubMed.')
    blocos = re.split(r"\n(?=\d+\.\s)", f)
    artigos = [b for b in blocos if re.match(r"\d+\.\s", b)]
    validos = []
    for b in artigos:
        titulo = b.splitlines()[0][:70]
        pmid = re.search(r"PMID[:\s]*(\d{6,9})", b)
        doi = re.search(r"10\.\d{4,9}/\S+", b) or re.search(r"DOI não informado no registro do PubMed.*pubmed\.ncbi\.nlm\.nih\.gov/\d+", b)
        uso = re.search(r"\n\s*-\s+\S", b)
        if not pmid:
            erros.append(f"sem PMID: {titulo}")
        if not doi:
            erros.append(f"sem DOI: {titulo}")
        if not uso:
            erros.append(f"sem anotação do que foi usado do artigo: {titulo}")
        if pmid and doi:
            m = re.search(r"\*\*([A-Za-zÀ-ÿ'\- ]+?)\s+[A-Z]{1,3}[,.\s]", b)
            ano = re.search(r"\b(19|20)\d{2}\b", b)
            validos.append(((m.group(1).strip() if m else ""), ano.group(0) if ano else ""))
    if len(validos) < MIN_ARTIGOS:
        erros.append(f"só {len(validos)} artigo(s) com PMID e DOI; mínimo {MIN_ARTIGOS}.")
    if not legenda.exists():
        erros.append("legenda.txt não existe.")
    else:
        lg = legenda.read_text(encoding="utf-8")
        if not re.search(r"refer[êe]ncias?", lg, re.I):
            erros.append('legenda.txt sem a seção "Referências".')
        else:
            for autor, ano in validos:
                sob = autor.split()[-1] if autor else ""
                if sob and sob.lower() not in lg.lower():
                    erros.append(f"legenda não cita {sob} ({ano}).")
    if spec.exists():
        txt = spec.read_text(encoding="utf-8")
        for marca in ("[FONTE?]", "TODO", "XX%", "??"):
            if marca in txt:
                erros.append(f'spec.json tem marcação pendente "{marca}".')
        try:
            json.loads(txt)
        except Exception as e:
            erros.append(f"spec.json inválido: {e}")
    return erros


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pasta = Path(sys.argv[1])
    erros = checar(pasta)
    if erros:
        print(f"BLOQUEADO ({pasta.name}): o carrossel não tem base científica registrada completa.")
        for e in erros:
            print(" -", e)
        sys.exit(1)
    print(f"ok: {pasta.name} tem base científica registrada (fontes.md + legenda).")
