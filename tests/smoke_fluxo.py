"""Fluxo humano e IA: resolver referência à mão, dados do campo, colagens conferidas, texto aberto, termômetro. Fontes externas simuladas."""
import json, re, pathlib
from playwright.sync_api import sync_playwright
raiz = pathlib.Path(__file__).resolve().parent.parent
H = {"access-control-allow-origin": "*"}
def js(r, d): r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(d))
LECUN = {"message": {"title": ["Deep learning"], "issued": {"date-parts": [[2015]]}, "container-title": ["Nature"], "DOI": "10.1038/nature14539", "author": [{"family": "LeCun"}]}}
RUM = {"message": {"title": ["Learning representations by back-propagating errors"], "issued": {"date-parts": [[1986]]}, "container-title": ["Nature"], "DOI": "10.1038/323533a0", "author": [{"family": "Rumelhart"}]}}
OA = {"cited_by_count": 100000, "counts_by_year": [{"year": 2025, "cited_by_count": 5000}], "is_retracted": False, "primary_topic": {"display_name": "Neural networks"}, "publication_year": 2015, "open_access": {"is_oa": True}, "ids": {}}
XML = "<article><front><article-meta><title-group><article-title>Learning representations by back-propagating errors</article-title></title-group><abstract><p>Resumo.</p></abstract></article-meta></front><body><sec><title>Results</title><p>The procedure repeatedly adjusts the weights of the connections in the network so as to minimize a measure of the difference.</p></sec></body></article>"
def rota(r):
    u = r.request.url
    if "europepmc" in u and "fullTextXML" in u: r.fulfill(status=200, content_type="text/xml", headers=H, body=XML)
    elif "europepmc" in u: js(r, {"resultList": {"result": [{"pmcid": "PMC999", "isOpenAccess": "Y"}]}})
    elif "api.crossref.org/works/10.1038%2Fnature14539" in u or "/works/10.1038/nature14539" in u: js(r, LECUN)
    elif "10.1038%2F323533a0" in u or "10.1038/323533a0" in u: js(r, RUM)
    elif "api.crossref.org/works?" in u: js(r, {"message": {"items": []}})
    elif "esearch.fcgi" in u: js(r, {"esearchresult": {"idlist": []}})
    elif "api.openalex.org/works/doi" in u: js(r, OA)
    elif "api.openalex.org" in u: js(r, {"results": []})
    else: js(r, {})
DOC = "Redes profundas aprendem representações [1]. A retropropagação ajusta os pesos da rede [2].\\n\\nReferências\\n\\n1. LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep learning. Nature, 521, 436-444. https://doi.org/10.1038/nature14539\\n\\n2. Rumelhart, D. (1986). Learning representations by back-propagating errors. Nature, 323, 533-536."
erros = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.on("console", lambda m: erros.append(m.text) if m.type == "error" else None)
    pg.route(re.compile(r"https://(api\.crossref\.org|eutils\.ncbi\.nlm\.nih\.gov|api\.openalex\.org|api\.semanticscholar\.org|doaj\.org|api\.datacite\.org|bdtd\.ibict\.br|repositorio\.usp\.br|www\.ebi\.ac\.uk)/"), rota)
    pg.goto((raiz / "mesa.html").as_uri())
    pg.evaluate("()=>{S.doc=\"%s\";coletar();ir(1)}" % DOC)
    pg.click("text=Verificar 2 referências")
    pg.wait_for_selector("text=Concluído: 2 consultadas.")
    t = pg.inner_text("main")
    assert "Precisam de você (1)" in t, t
    # resolver a não localizada por DOI
    pg.click("summary:has-text('2.')")
    pg.fill("input[id^=id]", "10.1038/323533a0")
    pg.click("text=Buscar por este identificador")
    pg.wait_for_selector("text=Aceitar este registro")
    assert "Título e ano combinam" in pg.inner_text("main")
    pg.click("text=Aceitar este registro")
    t = pg.inner_text("main")
    assert "Precisam de você (0)" in t and "Conferida por você" in t, t
    # Núcleo: dados do campo
    pg.evaluate("ir(2)")
    pg.click("text=Buscar dados do campo")
    pg.wait_for_selector("text=Dados do campo: 2 consultados.")
    if not pg.is_visible("summary:has-text('Leitura por IA')"): pg.click("summary:has-text('1.')")
    pg.click("summary:has-text('Leitura por IA')")
    tt=pg.inner_text("main")
    for k in ["Gráficos dos dados","Referências por ano de publicação","Citado 100000","copiar o prompt e abrir","Painel do core","Retratação ou correção","Seminal"]: assert k in tt, (k, tt)
    assert "Indicador de seminalidade" not in tt, tt
    # colagem no Núcleo, conferida e aplicada
    pg.fill("textarea[id^='ct-n:']", "estado seminal: sem prova\\ncontraponto: não\\nsustentação: vários grupos")
    pg.click("text=Enviar para conferência")
    assert pg.input_value("textarea[id^='ct-n:']") == ""
    assert "seminal: sem prova" in pg.inner_text("main")
    pg.click("text=Aplicar à ficha o que a IA concluiu")
    pg.click("text=Manter as 2 verificadas")
    # Texto integral: ref 1 com texto, ref 2 sem texto
    pg.evaluate("()=>{MD[S.refs[0].id]='# Deep learning\\n\\nDeep learning discovers intricate structure in large data sets by using the backpropagation algorithm.';ir(5)}")
    pg.evaluate("ir(4)")
    tt=pg.inner_text("main")
    assert "Índice" in tt and "Destaques" in tt, tt
    assert "seção" in tt, tt
    pg.fill("[data-q]", "backpropagation")
    pg.wait_for_selector("text=Guardar destaque")
    pg.select_option("select[id^=hm]", "Limitação")
    pg.fill("input[id^=hn]", "amostra pequena")
    pg.click("text=Guardar destaque >> nth=0")
    tt=pg.inner_text("main")
    assert "Limitação" in tt and "amostra pequena" in tt, tt
    pg.evaluate("ir(5)")
    pg.click("text=Rodar triagem")
    pg.evaluate("ir(6)")
    t = pg.inner_text("main")
    assert "sem texto da fonte" in t and "A retropropagação ajusta os pesos da rede" in t, t
    if not pg.is_visible("text=Buscar texto aberto"): pg.click("summary:has-text('[2]')")
    pg.click("text=Buscar texto aberto")
    pg.wait_for_selector("text=Texto aberto obtido")
    pg.evaluate("document.getElementById('ct-o:occ-2').closest('details').open=true")
    assert "sem paginação" in pg.inner_text("main")
    # colagem de IA com trecho literal e trecho inventado
    pg.fill("#ct-o\\:occ-2", "estado: provavelmente\\ntrecho literal: “The procedure repeatedly adjusts the weights of the connections in the network”\\nOutro: “Esta frase foi inventada pela IA e não existe na fonte nenhuma”")
    pg.click("details:has(#ct-o\\:occ-2) >> text=Enviar para conferência")
    pg.click("summary:has-text('Gemini')") if False else None
    html = pg.inner_text("main")
    assert "Literal encontrado na fonte" in html and "Não encontrado na fonte" in html and "1 trecho(s) literal(is) na fonte" in html, html
    # continuação de conversa
    pg.fill("#cq-o\\:occ-2", "E nos humanos?")
    pg.evaluate("()=>{window._cp=null;navigator.clipboard.writeText=t=>{window._cp=t;return Promise.resolve()}}")
    pg.click("details:has(#ct-o\\:occ-2) >> text=Copiar continuação")
    assert "E nos humanos?" in pg.evaluate("window._cp")
    # termômetro na decisão
    pg.evaluate("ir(7)")
    t = pg.inner_text("main")
    assert any(f in t for f in ["Confere", "Inconclusivo", "Provavelmente"]) and "Por quê" in t, t
    pg.screenshot(path="/tmp/mesa-decisao.png")
    b.close()
assert not erros, erros
print("OK: fluxo passou")
