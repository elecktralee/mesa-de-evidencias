"""Referência com título divergente: a Mesa mostra registros parecidos e o humano aceita. Fontes simuladas."""
import json, re, pathlib
from playwright.sync_api import sync_playwright
raiz = pathlib.Path(__file__).resolve().parent.parent
H = {"access-control-allow-origin": "*"}
def js(r, d): r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(d))
ITEM = {"title": ["Suicide risk on Christmas Eve, Christmas Day, New Year's Day, and Valentine's Day: a systematic review and meta-analysis"], "issued": {"date-parts": [[2025]]}, "container-title": ["Psychological Medicine"], "DOI": "10.1017/s0000000000000", "author": [{"family": "Yeh"}]}
def rota(r):
    u = r.request.url
    if "api.crossref.org/works?" in u: js(r, {"message": {"items": [ITEM]}})
    elif "esearch.fcgi" in u: js(r, {"esearchresult": {"idlist": []}})
    elif "api.openalex.org" in u: js(r, {"results": []})
    else: js(r, {})
DOC = "Feriados afetam o risco [1].\\n\\nReferências\\n\\n1. Yeh, Y.-H., et al. (2025). Holiday effects on suicide and self-harm: a systematic review and meta-analysis. Frontiers in Public Health, 13."
erros = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.route(re.compile(r"https://(api\.crossref\.org|eutils\.ncbi\.nlm\.nih\.gov|api\.openalex\.org|api\.semanticscholar\.org|doaj\.org|api\.datacite\.org|bdtd\.ibict\.br|repositorio\.usp\.br)/"), rota)
    pg.goto((raiz / "mesa.html").as_uri())
    pg.evaluate("()=>{S.doc=\"%s\";coletar();ir(1)}" % DOC)
    pg.click("text=Verificar 1 referência")
    pg.wait_for_selector("text=Concluído")
    pg.click("summary:has-text('1.')") if not pg.is_visible("text=Registros parecidos que a Mesa achou") else None
    t = pg.inner_text("main")
    assert "Registros parecidos que a Mesa achou" in t and "Suicide risk on Christmas Eve" in t and "Autor bate" in t, t
    assert "Onde a Mesa procurou" in t and "Crossref, por autor, ano e revista" in t and "Google Acadêmico" in t, t
    pg.click("text=Buscar de novo em todos os bancos")
    pg.wait_for_selector("text=Onde a Mesa procurou")
    pg.click("text=Este é o trabalho (aceitar)")
    t = pg.inner_text("main")
    assert "Precisam de você (0)" in t, t
    b.close()
assert not erros, erros
print("OK: parecidas passou")
