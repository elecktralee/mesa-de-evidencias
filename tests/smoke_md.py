import pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent
RUIM=("# WhenPromisesFail:A TheoryofTemporalFluctuationsinSuicide\n\n<!-- página 1 -->\n\nABSTRACT\n\n"+
 "Thisstudyexaminesthedailyfluctuationsofsuicidesduringtheweekandaroundholidaysintheunitedstatesusingnationaldata.Resultsshowthattheriskchangesaroundmajorholidays,withpeaksafterthepublicholidaysandlowerratesbefore.Theauthorsarguethattheexpectationofaneventcanpostponedeathuntilafterit.Thefindingswerereplicatedinseveralsamplesandperiods. "*30+
 "\n\nFigure2.SUICIDESBYDAYOFTHEWEEK,DAILYMEAN,UNITEDSTATES,1972-78.\n\nTable1.Sampleandvariabledescriptions\n\n## REFERENCES\n")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=b.new_page();erros=[];pg.on("pageerror",lambda e:erros.append(str(e)))
    pg.goto((ROOT/"mesa.html").as_uri())
    r=pg.evaluate("async t=>{const x=await repararTexto(t);return{ok:x.ok,sep:x.info.separadas,idx:indiceMd(x.texto).map(i=>i.tipo+': '+i.titulo),txt:x.texto.slice(0,160)}}",RUIM)
    assert r["ok"],r
    assert r["sep"]>20,r
    tipos=[i.split(":")[0] for i in r["idx"]]
    assert "tabela" in tipos and "figura" in tipos and "referências" in tipos,r
    assert "Promises Fail" in r["txt"],r
    assert not erros,erros
print("OK: markdown reparado e índice estrutural passou")
