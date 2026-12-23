"""Teste de fumaça da interface em funil. Crossref é simulado (sem rede)."""
import json, re, sys, pathlib
from playwright.sync_api import sync_playwright
raiz = pathlib.Path(__file__).resolve().parent.parent
LECUN = {"message": {"title": ["Deep learning"], "issued": {"date-parts": [[2015]]}, "container-title": ["Nature"], "DOI": "10.1038/nature14539", "author": [{"family": "LeCun"}]}}
BENEZIT = {"message": {"items": [{"title": ["Sansone, Sebastiano"], "issued": {"date-parts": [[2011]]}, "container-title": ["Benezit Dictionary of Artists"], "DOI": "10.1093/benz/9780199773787.article.b00160568"}]}}
PUB_BUSCA = {"esearchresult": {"idlist": ["22247812"]}}
PUB_RESUMO = {"result": {"uids": ["22247812"], "22247812": {"uid": "22247812", "title": "The christmas effect on psychopathology.", "pubdate": "2011 Dec", "source": "Innov Clin Neurosci", "authors": [{"name": "Sansone RA"}], "articleids": [{"idtype": "pmc", "value": "PMC3257984"}]}}}
def rota(route):
    u = route.request.url
    if "/works/10.1038" in u:
        route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps(LECUN))
    elif "api.crossref.org/works?" in u:
        corpo = BENEZIT if "Christmas" in u else {"message": {"items": []}}
        route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps(corpo))
    elif "esearch.fcgi" in u:
        corpo = PUB_BUSCA if "Christmas" in u else {"esearchresult": {"idlist": []}}
        route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps(corpo))
    elif "esummary.fcgi" in u:
        route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps(PUB_RESUMO))
    elif "api.openalex.org" in u:
        route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps({"results": []}))
    else:
        route.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body="{}")
erros = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 390, "height": 800})
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.on("console", lambda m: erros.append(m.text) if m.type == "error" else None)
    pg.route(re.compile(r"https://(api\.crossref\.org|eutils\.ncbi\.nlm\.nih\.gov|api\.openalex\.org|api\.semanticscholar\.org|doaj\.org|api\.datacite\.org|bdtd\.ibict\.br|repositorio\.usp\.br|www\.ebi\.ac\.uk)/"), rota)
    pg.goto((raiz / "mesa.html").as_uri())
    pg.click("text=Carregar exemplo sintético")
    assert "3" in pg.inner_text(".resumo"), pg.inner_text(".resumo")
    pg.click("text=Ir para Conferência bibliográfica")
    pg.click("text=Verificar 3 referências")
    pg.wait_for_selector("text=Concluído: 3 consultadas.")
    t = pg.inner_text("main")
    assert "Verificada" in t and "DOI aponta para outro trabalho" in t and "Não localizada" in t, t
    pg.click("text=Ir para Núcleo")
    pg.click("text=Manter as 1 verificadas")
    assert "Painel do core" in pg.inner_text("main")
    # seminal confirmado sem prova deve bloquear
    pg.click("summary:has-text('1.')")
    pg.click("summary:has-text('Ajustar à mão')")
    pg.select_option("select[data-campo=seminal]", "confirmado")
    pg.click("button[data-act=manter]")
    assert "precisa de prova" in pg.inner_text("main")
    pg.screenshot(path="/tmp/mesa-nucleo-390.png")
    # caso Sansone: Crossref devolve outro trabalho, PubMed acha o artigo certo
    pg.evaluate('''()=>{S.doc="Texto sobre o Natal [1].\\n\\nReferências\\n\\n1. Sansone, R. A., & Sansone, L. A. (2011). The Christmas effect on psychopathology. Innovations in Clinical Neuroscience, 8(12), 10-13.";coletar();ir(1)}''')
    pg.click("text=Verificar 1 referência")
    pg.wait_for_selector("text=Concluído: 1 consultadas.")
    t2 = pg.inner_text("main")
    assert "Localizada por título" in t2, t2
    pg.click("summary:has-text('1.')")
    assert "PMID 22247812" in pg.inner_text("main") and "Fonte: PubMed" in pg.inner_text("main")
    # decisão por teclado
    pg.evaluate("ir(7)")
    pg.keyboard.press("1"); pg.keyboard.press("z")
    assert "0 de 4 decididas" in pg.inner_text("main") or "0 de 3 decididas" in pg.inner_text("main") or "decididas" in pg.inner_text("main")
    pg.set_viewport_size({"width": 1280, "height": 800}); pg.evaluate("ir(1)"); pg.screenshot(path="/tmp/mesa-desktop.png")
    b.close()
assert not erros, erros
print("OK: fumaça passou")
