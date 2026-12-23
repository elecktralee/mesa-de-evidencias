import json, re, pathlib
from playwright.sync_api import sync_playwright
raiz = pathlib.Path(__file__).resolve().parent.parent
H = {"access-control-allow-origin": "*"}
def js(r, d): r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(d))
def rota(r):
    u = r.request.url
    if "api.crossref.org/works?" in u:
        js(r, {"message": {"items": [{"title": ["What Makes for a Merry Christmas?"], "issued": {"date-parts": [[2002]]}, "container-title": ["Journal of Happiness Studies"], "DOI": "10.1023/a:1015086030718", "author": [{"family": "Kasser", "given": "T."}]}]}})
    else: js(r, {})
DOC = "O Natal estressa [x]. No estudo clássico, Kasser e Sheldon (2002) mostraram algo. Já Gabennesch discute expectativas.\n\nReferências\n\n1. Sheldon, K. M. (2001). Outro trabalho. Revista X, 1.\n2. Gabennesch, H. (1988). When promises fail. Soc Forces, 1."
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(); erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.route(re.compile(r"https://(api\.crossref\.org|api\.openalex\.org|eutils\.ncbi\.nlm\.nih\.gov|api\.semanticscholar\.org|doaj\.org|api\.datacite\.org|www\.ebi\.ac\.uk)/"), rota)
    pg.goto((raiz / "mesa.html").as_uri())
    pg.fill("#doc", DOC); pg.click("text=Coletar referências e citações")
    pg.wait_for_selector("text=Citações sem referência")
    t = pg.inner_text("main")
    assert "Kasser" in t, t
    # candidata na lista: Sheldon bate com o nome da citação
    if "É esta, ligar" in t:
        pg.click("text=É esta, ligar >> nth=0")
    else:
        pg.click("text=Procurar nos bancos >> nth=0"); pg.wait_for_selector("text=É este: acrescentar")
        pg.click("text=É este: acrescentar >> nth=0")
    t = pg.inner_text("main")
    assert "Citações sem referência (0)" in t, t
    b.close()
assert not erros, erros
print("OK: órfãs passou")
