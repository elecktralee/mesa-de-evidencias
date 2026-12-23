import json, re, pathlib
from playwright.sync_api import sync_playwright
URL = pathlib.Path(__file__).resolve().parent.parent / "buscador.html"
def js(r, o): r.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps(o))
def rota(r):
    u = r.request.url
    if "api.openalex.org/authors" in u:
        js(r, {"results": [{"id": "https://openalex.org/A1", "display_name": "Ana Teste", "works_count": 3, "cited_by_count": 60, "last_known_institutions": [{"display_name": "USP"}]}]})
    elif "api.openalex.org/works" in u:
        assert "author.id:A1" in u, u
        js(r, {"results": [
          {"title": "Paper A", "publication_year": 2015, "doi": "https://doi.org/10.1/a", "cited_by_count": 30, "authorships": [{"author": {"display_name": "Ana Teste"}}], "primary_location": {"source": {"display_name": "J1"}}},
          {"title": "Paper B", "publication_year": 2020, "doi": "https://doi.org/10.1/b", "cited_by_count": 4, "authorships": [], "primary_location": None},
          {"title": "Paper C", "publication_year": 2021, "doi": None, "cited_by_count": 2, "authorships": [], "primary_location": None}]})
    elif "api.crossref.org" in u:
        js(r, {"message": {"items": [{"title": ["Paper A"], "DOI": "10.1/A", "is-referenced-by-count": 33, "issued": {"date-parts": [[2015]]}, "author": [{"given": "Ana", "family": "Teste"}], "container-title": ["J1"]}]}})
    else: js(r, {})
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(); erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.route(re.compile(r"https://(api\.crossref\.org|api\.openalex\.org|api\.semanticscholar\.org|www\.ebi\.ac\.uk)/"), rota)
    pg.goto(URL.as_uri())
    pg.fill("#autor", "Ana Teste"); pg.fill("#termos", "teste")
    pg.click("#go")
    pg.wait_for_selector("text=Usar este autor e buscar"); pg.click("#ok-au")
    pg.wait_for_selector("h2:has-text(\"Resultados\")")
    t = pg.inner_text("main")
    for k in ["Paper A", "Paper B", "Paper C", "índice h", "33", "30", "OpenAlex", "Crossref"]: assert k in t, (k, t)
    # h-index: maiores citações 33,4,2 -> h=2 ; g=2 (37>=4, 39<9)
    assert pg.inner_text(".resumo").replace("\n"," ").startswith("3 trabalhos"), pg.inner_text(".resumo")
    assert "2\níndice h" in pg.inner_text(".resumo"), pg.inner_text(".resumo")
    pg.uncheck("[data-i='0']")
    assert pg.inner_text(".resumo").startswith("2\ntrabalhos")
    with pg.expect_download() as d: pg.click("#csv")
    assert "Paper B" in pathlib.Path(d.value.path()).read_text(encoding="utf-8")
    b.close()
assert not erros, erros
print("OK: buscador passou")
