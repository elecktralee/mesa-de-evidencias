import pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=b.new_page();erros=[];pg.on("pageerror",lambda e:erros.append(str(e)))
    pg.goto((ROOT/"mesa.html").as_uri())
    h=pg.evaluate("""()=>{S.doc="Texto (Lee et al., 2020).";S.refs=[{id:"r1",n:1,raw:"Lee, A. (2020). Teste. Rev. https://doi.org/10.1000/x",year:"2020",doi:"10.1000/x",keep:true}];S.occ=[{id:"o1",raw:"(Lee et al., 2020)",frase:"Texto (Lee et al., 2020).",refIds:["r1"],pagina:1,pos:1}];S.dups=[];S.orfasRefs=[];S.hl={};
     MD.r1="# Teste\\n\\n"+"Texto de método e resultado. ".repeat(30);return cuidados()+mapaLigacoes()+e8()}""")
    assert "Cobertura honesta" in h and "Mapa das ligações" in h and "<svg" in h, h[:300]
    z=pg.evaluate("()=>pastaMesa().size")
    assert z>200
    assert not erros,erros
print("OK: cuidados e mapa passou")
