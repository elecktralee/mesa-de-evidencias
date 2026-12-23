"""DOI divergente (troca de informação) e executor simulado. Fontes e executor simulados."""
import json, re, pathlib
from playwright.sync_api import sync_playwright
raiz = pathlib.Path(__file__).resolve().parent.parent
H = {"access-control-allow-origin": "*", "access-control-allow-headers": "*"}
def js(r, d): r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(d))
REAL = {"title": ["Who is afraid of Christmas? The effect of Christmas and Easter holidays on psychiatric hospitalizations and emergencies"], "issued": {"date-parts": [[2023]]}, "container-title": ["Frontiers in Psychiatry"], "DOI": "10.3389/fpsyt.2022.1049935", "author": [{"family": "Schneider"}]}
OUTRO = {"title": ["Ethics is nothing other than reverence for life and data"], "issued": {"date-parts": [[2023]]}, "container-title": ["Journal X"], "DOI": "10.69554/mznc4549", "author": [{"family": "Schneider"}]}
chamadas = {"exec": 0}
def rota(r):
    u = r.request.url
    if r.request.method == "OPTIONS": r.fulfill(status=204, headers=H); return
    if "deepseek" in u:
        chamadas["exec"] += 1
        assert r.request.headers.get("authorization") == "Bearer chave-teste"
        js(r, {"choices": [{"message": {"content": "estado seminal: não\ncontraponto: não\nsustentação: vários grupos"}}]}); return
    if "10.69554%2Fmznc4549" in u: js(r, {"message": OUTRO})
    elif "api.crossref.org/works?" in u: js(r, {"message": {"items": [REAL]}})
    elif "esearch.fcgi" in u: js(r, {"esearchresult": {"idlist": []}})
    else: js(r, {})
DOC = "Feriados afetam a saúde mental [1].\\n\\nReferências\\n\\n1. Schneider, E., et al. (2023). The influence of Christmas and other holidays on psychiatric emergency department utilization: a systematic review and clinical series. Frontiers in Psychiatry, 14. https://doi.org/10.69554/mznc4549"
erros = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.route(re.compile(r"https://(api\.crossref\.org|eutils\.ncbi\.nlm\.nih\.gov|api\.openalex\.org|api\.semanticscholar\.org|doaj\.org|api\.datacite\.org|bdtd\.ibict\.br|repositorio\.usp\.br|www\.ebi\.ac\.uk|api\.deepseek\.com)/"), rota)
    pg.goto((raiz / "mesa.html").as_uri())
    pg.evaluate("()=>{S.doc=\"%s\";coletar();ir(1)}" % DOC)
    pg.click("text=Verificar 1 referência")
    pg.wait_for_selector("text=Concluído")
    if not pg.is_visible("text=Registros parecidos que a Mesa achou"): pg.click("summary:has-text('1.')")
    t = pg.inner_text("main")
    assert "o DOI informado na referência aponta para este registro" in t, t
    assert "Crossref, pelo DOI informado" in t and "Bases e IAs de busca" in t and "Buscar na própria revista" in t, t
    pg.click("text=Não é este, ver o próximo")
    assert "Registro 2 de" in pg.inner_text("main") and "Who is afraid of Christmas" in pg.inner_text("main")
    pg.click("text=Este é o trabalho (aceitar)")
    assert "Precisam de você (0)" in pg.inner_text("main")
    # executor
    pg.evaluate("()=>{S.refs[0].keep=true;S.refs[0].campo={citacoes:1,ult5:1,revista:null,citantes:[]};ir(2)}")
    if not pg.is_visible("summary:has-text('Leitura por IA')"): pg.click("summary:has-text('1.')")
    pg.click("summary:has-text('Leitura por IA')")
    pg.click("summary:has-text('Executor')")
    pg.fill("[data-ex=chave]", "chave-teste")
    pg.click("text=Salvar neste navegador")
    pg.click("text=Rodar no executor")
    pg.wait_for_selector("text=Resposta do executor recebida")
    assert chamadas["exec"] == 1
    assert "executor" in pg.inner_text("main")
    assert "chave-teste" not in json.dumps(pg.evaluate("localStorage.getItem('mesa-v2')"))
    b.close()
assert not erros, erros
print("OK: executor passou")
