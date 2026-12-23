#!/usr/bin/env python3
"""Mesa de Evidências — pipeline determinístico, sem IA generativa.

Entrada: PDF de documento inicial. Saída local: coleta de referências e
ocorrências, validação DOI (Crossref/OpenAlex), busca de PDF OA
(OpenAlex/Europe PMC/Unpaywall opcional), conversão local PDF->Markdown
(pdftotext, marcador de página) e confronto formal ocorrência x fonte.

Uso:
  mesa_pipeline.py documento.pdf pasta_saida [--limite-downloads N] [--sem-rede]

Não sobe nada; PDFs e Markdown integrais ficam na pasta de saída local.
"""
import argparse, csv, hashlib, json, os, re, shutil, subprocess, sys, time, unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
sys.path.insert(0, str(Path(__file__).resolve().parent))
from formatos import inventario_arquivo, cobertura_catalogo, converter_vetorial

UA = "MesaEvidencias/0.1 (pipeline deterministico; contato via repo elecktralee/mesa-de-evidencias)"
STOP = set("the and for with from that this are was were has have had not but can could may might also than then into over under between within using used use based study studies results result data analysis model models method methods research paper article efeito efeitos estudo estudos resultados dados análise modelo método pesquisa artigo para com uma uns das dos nas nos pelo pela pelos pelas como mais menos entre sobre após antes durante quando onde foram sendo sido esta este isso essa esse suas seus".split())

def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def tokens(s):
    return [t for t in norm(s).split() if len(t) > 2 and t not in STOP]

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()

# ---------- coleta ----------
def clean_line(line):
    line = re.sub(r"\s{2,}\d{1,4}\s*$", "", line.rstrip())
    return line.strip()

def pdf_pages(pdf):
    info = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    out = []
    for p in range(1, pages + 1):
        txt = subprocess.check_output(["pdftotext", "-layout", "-f", str(p), "-l", str(p), str(pdf), "-"], text=True, errors="replace")
        lines = [clean_line(x) for x in txt.splitlines()]
        lines = [x for x in lines if x and "https://doi.org/10.3390/xxxxx" not in x and not re.match(r"^Encyclopedia 2026", x)]
        out.append(lines)
    return pages, out

def coletar(pdf):
    pages, page_lines = pdf_pages(pdf)
    ref_start = None
    for pi, lines in enumerate(page_lines):
        for li, line in enumerate(lines):
            if re.match(r"^(References|Referências|Bibliography|Bibliografia)\s*$", line, re.I):
                ref_start = (pi, li)
    if not ref_start: raise SystemExit("Seção de referências não localizada")
    rp, rl = ref_start
    refs, cur = [], None
    for pi in range(rp, pages):
        lines = page_lines[pi][rl+1:] if pi == rp else page_lines[pi]
        for line in lines:
            if line.startswith("Disclaimer/Publisher"):
                if cur: refs.append(cur); cur = None
                break
            m = re.match(r"^(\d{1,3})\.\s+(.*)", line)
            expected = (cur["numero"] + 1) if cur else ((refs[-1]["numero"] + 1) if refs else 1)
            if m and int(m.group(1)) == expected:
                if cur: refs.append(cur)
                cur = {"numero": int(m.group(1)), "pagina_inicio": pi + 1, "texto": m.group(2)}
            elif cur:
                cur["texto"] += " " + line
        if cur is None and pi > rp: break
    if cur: refs.append(cur)
    doi_re = re.compile(r"10\.\d{4,9}/[^\s]+", re.I)
    for r in refs:
        r["texto"] = re.sub(r"\s+", " ", r["texto"]).strip()
        t = re.sub(r"(10\.\d{4,9}/[^\s]*?)-\s+([A-Za-z0-9])", r"\1-\2", r["texto"])
        ds = []
        for d in doi_re.findall(t):
            d = d.rstrip(".,;)")
            if d.lower() != "10.3390/xxxxx" and d not in ds: ds.append(d)
        r["doi"] = ds[0] if ds else ""
        y = re.search(r"\b(18|19|20)\d{2}\b", r["texto"])
        r["ano"] = y.group(0) if y else ""
        r["primeiro_autor"] = r["texto"].split(",")[0].strip()
    heading_re = re.compile(r"^(\d+(?:\.\d+)*\.?\s+[A-Z][A-Za-z ,\-:]{2,80}|Definition|Abstract|Keywords.*|Introduction|Conclusions?|Discussion|Methods?|Results?)$")
    occ, cited, ambiguous = [], set(), []
    for pi in range(0, rp + 1):
        lines = page_lines[pi][:rl] if pi == rp else page_lines[pi]
        section, para, para_no = "", [], 0
        def flush():
            nonlocal para_no
            if not para: return
            para_no += 1
            text = re.sub(r"\s+", " ", " ".join(para)).strip()
            for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text):
                for m in re.finditer(r"\[([0-9,\-–\s]+)\]", sent):
                    raw = m.group(1).strip(); nums = []
                    for part in raw.split(","):
                        part = part.strip()
                        mm = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", part)
                        if mm:
                            a, b = map(int, mm.groups())
                            if b - a > 50: ambiguous.append({"pagina": pi+1, "citacao": raw, "frase": sent.strip()}); continue
                            nums += list(range(a, b + 1))
                        elif part.isdigit(): nums.append(int(part))
                    for n in nums:
                        cited.add(n)
                        occ.append({"referencia": n, "pagina": pi+1, "secao": section,
                                    "paragrafo_pagina": para_no, "citacao": f"[{raw}]", "frase": sent.strip()})
            para.clear()
        for line in lines:
            if heading_re.match(line) and len(line) < 100:
                flush(); section = line; continue
            if len(line) < 3: continue
            para.append(line)
            if len(line) < 75 and re.search(r"[.!?]\s*(\[[0-9,\-–\s]+\])?\s*$", line): flush()
        flush()
    counts = Counter(o["referencia"] for o in occ)
    for r in refs: r["ocorrencias"] = counts[r["numero"]]
    ref_nums = {r["numero"] for r in refs}
    return {"paginas": pages, "pagina_referencias": rp + 1, "refs": refs, "occ": occ,
            "sem_ref": sorted(cited - ref_nums), "sem_cit": sorted(ref_nums - cited), "ambiguas": ambiguous}

# ---------- rede com cache ----------
class Rede:
    def __init__(self, cache_dir, ativa=True):
        self.dir = Path(cache_dir); self.dir.mkdir(parents=True, exist_ok=True); self.ativa = ativa
    def get_json(self, url):
        key = hashlib.sha256(url.encode()).hexdigest()
        f = self.dir / (key + ".json")
        if f.exists():
            d = json.loads(f.read_text(encoding="utf-8"))
            return d["status"], d["body"], d.get("erro", "")
        if not self.ativa: return 0, None, "rede desligada"
        status, body, erro = 0, None, ""
        try:
            req = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urlopen(req, timeout=20) as r:
                status = r.status; body = json.loads(r.read().decode("utf-8", "replace"))
        except HTTPError as e:
            status = e.code; erro = f"HTTP {e.code}"
        except Exception as e:
            erro = f"{type(e).__name__}: {e}"
        f.write_text(json.dumps({"url": url, "status": status, "body": body, "erro": erro}, ensure_ascii=False), encoding="utf-8")
        return status, body, erro

def validar_e_oa(ref, rede):
    """Retorna dict de validação/OA para uma referência com DOI."""
    doi = ref["doi"]; out = {"numero": ref["numero"], "doi": doi, "doi_estado": "sem_doi",
        "titulo_api": "", "ano_api": "", "divergencia": "", "retratacao": "", "correcao": "",
        "oa_estado": "nao_procurado", "oa_url": "", "oa_fonte": "", "erros": []}
    if not doi: return out
    # Crossref
    st, body, erro = rede.get_json(f"https://api.crossref.org/works/{quote(doi, safe='')}")
    cr = (body or {}).get("message") if isinstance(body, dict) else None
    if st == 200 and cr:
        out["doi_estado"] = "valido_crossref"
        out["titulo_api"] = (cr.get("title") or [""])[0]
        try: out["ano_api"] = str(cr["issued"]["date-parts"][0][0])
        except Exception: pass
        rel = cr.get("relation") or {}
        for k, v in rel.items():
            if "retract" in k.lower(): out["retratacao"] = k
            if "correct" in k.lower() or "update" in k.lower(): out["correcao"] = k
        if cr.get("update-to"): out["correcao"] = "update-to"
    elif st == 404:
        out["doi_estado"] = "nao_encontrado_crossref"
    else:
        out["doi_estado"] = "erro_crossref"; out["erros"].append(f"crossref {erro or st}")
    # OpenAlex
    st, body, erro = rede.get_json(f"https://api.openalex.org/works/https://doi.org/{quote(doi, safe='/')}")
    oa = body if st == 200 and isinstance(body, dict) and body.get("id") else None
    if oa:
        if out["doi_estado"] != "valido_crossref": out["doi_estado"] = "valido_openalex"
        if not out["titulo_api"]: out["titulo_api"] = oa.get("display_name") or ""
        if not out["ano_api"] and oa.get("publication_year"): out["ano_api"] = str(oa["publication_year"])
        if oa.get("is_retracted"): out["retratacao"] = "is_retracted_openalex"
        locs = []
        best = oa.get("best_oa_location") or {}
        if best.get("pdf_url"): locs.append((best["pdf_url"], "openalex_best_oa"))
        for loc in oa.get("locations") or []:
            if loc.get("is_oa") and loc.get("pdf_url"): locs.append((loc["pdf_url"], "openalex_location_oa"))
        if locs:
            out["oa_estado"] = "oa_localizado"; out["oa_url"], out["oa_fonte"] = locs[0]
            out["oa_urls"] = locs
        elif (oa.get("open_access") or {}).get("is_oa"):
            out["oa_estado"] = "oa_sem_pdf_direto"; out["oa_url"] = (oa["open_access"].get("oa_url") or ""); out["oa_fonte"] = "openalex_oa_url"
        else:
            out["oa_estado"] = "sem_oa_openalex"
    elif st not in (404,):
        out["erros"].append(f"openalex {erro or st}")
    # Europe PMC (OA biomédico)
    if out["oa_estado"] not in ("oa_localizado",):
        q = quote(f'DOI:"{doi}"')
        st, body, erro = rede.get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&resultType=core")
        try:
            res = body["resultList"]["result"][0]
            if res.get("isOpenAccess") == "Y":
                for u in (res.get("fullTextUrlList") or {}).get("fullTextUrl", []):
                    if u.get("documentStyle") == "pdf" and u.get("url"):
                        out["oa_estado"] = "oa_localizado"; out["oa_url"] = u["url"]; out["oa_fonte"] = "europepmc"
                        out.setdefault("oa_urls", []).append((u["url"], "europepmc")); break
                if out["oa_estado"] != "oa_localizado" and res.get("pmcid"):
                    out["oa_estado"] = "oa_localizado"
                    out["oa_url"] = f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={res['pmcid']}&blobtype=pdf"
                    out["oa_fonte"] = "europepmc_pmc"
                    out.setdefault("oa_urls", []).append((out["oa_url"], "europepmc_pmc"))
        except Exception:
            if erro: out["erros"].append(f"europepmc {erro}")
    # Unpaywall opcional (exige e-mail de contato configurado)
    email = os.environ.get("UNPAYWALL_EMAIL", "")
    if email and out["oa_estado"] not in ("oa_localizado",):
        st, body, erro = rede.get_json(f"https://api.unpaywall.org/v2/{quote(doi, safe='')}?email={quote(email)}")
        loc = (body or {}).get("best_oa_location") or {}
        if loc.get("url_for_pdf"):
            out["oa_estado"] = "oa_localizado"; out["oa_url"] = loc["url_for_pdf"]; out["oa_fonte"] = "unpaywall"
    # divergência título/ano
    div = []
    if out["titulo_api"]:
        tt = set(tokens(out["titulo_api"])); rt = set(tokens(ref["texto"]))
        if tt and len(tt & rt) / len(tt) < 0.5: div.append("titulo_api_pouco_presente_na_referencia")
    if out["ano_api"] and ref["ano"] and out["ano_api"] != ref["ano"]:
        div.append(f"ano_ref_{ref['ano']}_api_{out['ano_api']}")
    out["divergencia"] = ";".join(div)
    out["erros"] = "; ".join(out["erros"])
    return out

def baixar(url, destino, limite_mb=60):
    req = Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*"})
    with urlopen(req, timeout=60) as r:
        data = r.read(limite_mb * 1024 * 1024 + 1)
    if len(data) > limite_mb * 1024 * 1024: raise ValueError("PDF acima do limite")
    if not data.startswith(b"%PDF"): raise ValueError(f"resposta nao e PDF ({data[:20]!r})")
    destino.write_bytes(data)
    return len(data), sha256_bytes(data)

def converter(pdf, md_destino):
    """PDF -> MD local com marcador de página. Retorna (paginas, chars, escaneado_provavel)."""
    info = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    partes, total_chars = [], 0
    for p in range(1, pages + 1):
        txt = subprocess.check_output(["pdftotext", "-layout", "-f", str(p), "-l", str(p), str(pdf), "-"], text=True, errors="replace")
        txt = txt.strip(); total_chars += len(txt)
        partes.append(f"\n\n<!-- pagina: {p} -->\n\n## Página {p}\n\n{txt}\n")
    escaneado = total_chars < 200 * max(pages, 1)
    cab = f"# {pdf.stem}\n\n<!-- fonte_pdf: {pdf.name} | paginas: {pages} | conversao: pdftotext -layout | figuras_tabelas: nao extraidas nesta etapa, conferir recorte no PDF -->\n"
    if escaneado:
        cab += "\n> Cobertura parcial: pouco texto extraível, provável PDF escaneado. OCR necessário; ferramenta OCR local não executada nesta rodada se ausente.\n"
    md_destino.write_text(cab + "".join(partes), encoding="utf-8")
    return pages, total_chars, escaneado

# ---------- confronto formal ----------
def chunks_md(md_path):
    texto = Path(md_path).read_text(encoding="utf-8", errors="replace")
    chunks, pagina, secao = [], 0, ""
    for bloco in re.split(r"\n\s*\n", texto):
        m = re.search(r"<!-- pagina: (\d+) -->", bloco)
        if m: pagina = int(m.group(1))
        h = re.match(r"#{1,6}\s+(.+)", bloco.strip())
        if h and not h.group(1).startswith("Página"): secao = h.group(1).strip()
        limpo = re.sub(r"<!--.*?-->", "", bloco, flags=re.S).strip()
        limpo = re.sub(r"^#{1,6}\s+.*$", "", limpo, flags=re.M).strip()
        if len(limpo) > 40:
            chunks.append({"pagina": pagina, "secao": secao, "texto": re.sub(r"\s+", " ", limpo)})
    return chunks

NEG = {"not", "no", "never", "without", "nao", "nunca", "sem", "nenhum"}
def confrontar(frase, chunks):
    ft = set(tokens(frase)); nums_f = set(re.findall(r"\d+(?:[.,]\d+)?", frase))
    melhor, melhor_score = None, 0.0
    for c in chunks:
        ct = set(tokens(c["texto"]))
        if not ft or not ct: continue
        score = len(ft & ct) / len(ft)
        if score > melhor_score: melhor, melhor_score = c, score
    if melhor is None or melhor_score < 0.18:
        return {"estado": "nao_localizado", "score": round(melhor_score, 3), "pagina_fonte": "",
                "trecho": "", "motivo": "busca local nao achou trecho candidato suficiente no MD da fonte"}
    ct = set(tokens(melhor["texto"])); nums_c = set(re.findall(r"\d+(?:[.,]\d+)?", melhor["texto"]))
    neg_f, neg_c = bool(ft & NEG), bool(ct & NEG)
    nums_ok = (not nums_f) or bool(nums_f & nums_c)
    if nums_f and not nums_ok and melhor_score >= 0.35:
        estado, motivo = "consta_diferente", f"termos batem ({melhor_score:.2f}) mas numero da frase {sorted(nums_f)} nao aparece no trecho"
    elif neg_f != neg_c and melhor_score >= 0.35:
        estado, motivo = "consta_diferente", "negacao presente em um lado e ausente no outro"
    elif melhor_score >= 0.45 and nums_ok:
        estado, motivo = "consta_forte", f"sobreposicao de termos {melhor_score:.2f} e numeros compativeis"
    elif melhor_score >= 0.28:
        estado, motivo = "consta_parcial", f"sobreposicao parcial de termos {melhor_score:.2f}; conferir populacao/metodo/desfecho"
    else:
        estado, motivo = "nao_localizado", f"melhor candidato fraco ({melhor_score:.2f})"
    trecho = melhor["texto"][:320]
    return {"estado": estado, "score": round(melhor_score, 3), "pagina_fonte": melhor["pagina"],
            "trecho": trecho, "motivo": motivo}


# ---------- formatos ----------
def inventariar_formatos(pdf, out):
    """Inventaria documento inicial + fontes baixadas; grava formatos.csv/json."""
    alvos = [Path(pdf)] + sorted((out / "fontes_pdf").glob("*.pdf")) if (out / "fontes_pdf").exists() else [Path(pdf)]
    linhas = [inventario_arquivo(a) for a in alvos]
    # conversao vetorial legada solta em entrada/ (EMF/WMF/EPS/PS), se houver
    conversoes = []
    entrada = out / "entrada"
    if entrada.exists():
        for a in sorted(entrada.iterdir()):
            if a.is_file() and a.suffix.lower() in (".emf", ".wmf", ".eps", ".ps"):
                conversoes.append(converter_vetorial(a, out / "figuras_convertidas", "svg"))
    tot_img, por_formato = 0, Counter()
    for l in linhas:
        d = l.get("detalhe") or {}
        tot_img += d.get("imagens_total", 0)
        for f, n in (d.get("por_formato") or {}).items(): por_formato[f] += n
        for f, n in (d.get("midia_embutida") or {}).items(): por_formato[f] += n
    resumo = {"arquivos_inventariados": len(linhas), "imagens_embutidas_total": tot_img,
              "imagens_por_formato": dict(sorted(por_formato.items())),
              "documentos_por_formato": dict(Counter(l["formato"] for l in linhas)),
              "conversoes_vetoriais": conversoes, "catalogo_cobertura": cobertura_catalogo()}
    with open(out / "formatos.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["arquivo","formato","categoria","suporte","imagens_total","paginas_com_imagem","por_formato","paginas_texto_fraco","sinais","erros"])
        w.writeheader()
        for l in linhas:
            d = l.get("detalhe") or {}
            w.writerow({"arquivo": l["arquivo"], "formato": l["formato"], "categoria": l["categoria"],
                        "suporte": l["suporte"], "imagens_total": d.get("imagens_total", ""),
                        "paginas_com_imagem": d.get("paginas_com_imagem", ""),
                        "por_formato": json.dumps(d.get("por_formato") or d.get("midia_embutida") or {}, ensure_ascii=False),
                        "paginas_texto_fraco": ",".join(map(str, d.get("paginas_texto_fraco") or [])),
                        "sinais": json.dumps(d.get("sinais") or {}, ensure_ascii=False),
                        "erros": "; ".join(l.get("erros") or [])})
    (out / "formatos.json").write_text(json.dumps({"resumo": resumo, "arquivos": linhas}, ensure_ascii=False, indent=2), encoding="utf-8")
    return resumo

def secao_formatos_md(resumo):
    linhas = ["<!-- formatos:inicio -->", "## Formatos e cobertura", "",
        f"- Arquivos inventariados: {resumo['arquivos_inventariados']} | documentos por formato: {resumo['documentos_por_formato']}",
        f"- Imagens embutidas: {resumo['imagens_embutidas_total']} | por formato: {resumo['imagens_por_formato']}",
        "- EMF/WMF/EPS/PS soltos em `entrada/` sao convertidos p/ SVG via LibreOffice se instalado; sem ferramenta/falha = travamento declarado.",
        "- EMF ja rasterizado dentro de PDF nao e mais EMF: aparece como imagem raster (flate/jpeg/ccitt/jp2/jbig2) e exige recorte+pagina, leitura nao presumida.",
        "- Catalogo completo imagem/documento/formula-tabela com suporte por formato: `formatos.json` (catalogo_cobertura) e `formatos.csv`.",
        "<!-- formatos:fim -->"]
    return "\n".join(linhas)

# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("saida")
    ap.add_argument("--sem-rede", action="store_true")
    ap.add_argument("--limite-downloads", type=int, default=0, help="0 = sem limite")
    ap.add_argument("--inventario-formatos", action="store_true", help="so inventaria formatos do documento + fontes_pdf existentes e atualiza relatorio/contagens")
    args = ap.parse_args()
    pdf, out = Path(args.pdf), Path(args.saida)
    (out / "fontes_pdf").mkdir(parents=True, exist_ok=True)
    (out / "fontes_md").mkdir(parents=True, exist_ok=True)
    if args.inventario_formatos:
        resumo = inventariar_formatos(pdf, out)
        cont = {}
        if (out / "contagens.json").exists():
            cont = json.loads((out / "contagens.json").read_text(encoding="utf-8"))
        cont.update({"formatos_arquivos_inventariados": resumo["arquivos_inventariados"],
                     "formatos_imagens_embutidas_total": resumo["imagens_embutidas_total"],
                     "formatos_imagens_por_formato": resumo["imagens_por_formato"],
                     "formatos_documentos_por_formato": resumo["documentos_por_formato"]})
        (out / "contagens.json").write_text(json.dumps(cont, ensure_ascii=False, indent=2), encoding="utf-8")
        rel = out / "relatorio.md"
        texto = rel.read_text(encoding="utf-8") if rel.exists() else f"# Pipeline Mesa — {pdf.name}\n"
        texto = re.sub(r"<!-- formatos:inicio -->.*?<!-- formatos:fim -->", secao_formatos_md(resumo), texto, flags=re.S) \
            if "<!-- formatos:inicio -->" in texto else texto.rstrip() + "\n\n" + secao_formatos_md(resumo) + "\n"
        rel.write_text(texto, encoding="utf-8")
        print(json.dumps(resumo, ensure_ascii=False, indent=2)); return
    coleta = coletar(pdf); refs, occ = coleta["refs"], coleta["occ"]
    rede = Rede(out / "cache_api", ativa=not args.sem_rede)
    with ThreadPoolExecutor(max_workers=4) as ex:
        validacoes = list(ex.map(lambda r: validar_e_oa(r, rede), refs))
    val = {v["numero"]: v for v in validacoes}
    # download + conversão
    downloads = 0
    for r in refs:
        v = val[r["numero"]]
        v.update({"download_estado": "nao_tentado", "pdf_local": "", "pdf_bytes": "", "pdf_sha256": "",
                  "conversao_estado": "nao_convertido", "md_local": "", "md_paginas": "", "md_chars": "", "cobertura": ""})
        if v["oa_estado"] == "oa_localizado" and v["oa_url"]:
            if args.limite_downloads and downloads >= args.limite_downloads:
                v["download_estado"] = "adiado_limite"; continue
            destino = out / "fontes_pdf" / f"ref-{r['numero']:03d}.pdf"
            tentativas = v.get("oa_urls") or [(v["oa_url"], v["oa_fonte"])]
            erros_dl = []
            if destino.exists() and destino.read_bytes()[:4] == b"%PDF":
                data = destino.read_bytes(); v["pdf_bytes"], v["pdf_sha256"] = len(data), sha256_bytes(data)
                v["download_estado"] = "ja_existia"; v["pdf_local"] = str(destino.relative_to(out))
            else:
                for url_try, fonte_try in tentativas:
                    try:
                        v["pdf_bytes"], v["pdf_sha256"] = baixar(url_try, destino)
                        v["download_estado"] = "baixado"; v["oa_url"], v["oa_fonte"] = url_try, fonte_try
                        v["pdf_local"] = str(destino.relative_to(out)); downloads += 1; break
                    except Exception as e:
                        erros_dl.append(f"{fonte_try} {type(e).__name__}: {e}")
                else:
                    v["download_estado"] = "falhou"
                if erros_dl:
                    v["erros"] = (v["erros"] + "; download " + " | ".join(erros_dl)).strip("; ")
            if v["download_estado"] in ("baixado", "ja_existia"):
                md = out / "fontes_md" / f"ref-{r['numero']:03d}.md"
                try:
                    pag, chars, esc = converter(destino, md)
                    v.update({"conversao_estado": "convertido", "md_local": str(md.relative_to(out)),
                              "md_paginas": pag, "md_chars": chars,
                              "cobertura": "parcial_provavel_escaneado_ocr_necessario" if esc else "texto_extraivel_figuras_tabelas_nao_extraidas"})
                except Exception as e:
                    v["conversao_estado"] = "falhou"; v["erros"] = (v["erros"] + f"; conversao {e}").strip("; ")
    # confronto
    chunks_cache = {}
    confrontos = []
    for o in occ:
        v = val.get(o["referencia"])
        base = {"referencia": o["referencia"], "pagina_documento": o["pagina"], "citacao": o["citacao"], "frase": o["frase"]}
        if v and v["conversao_estado"] == "convertido":
            if o["referencia"] not in chunks_cache:
                chunks_cache[o["referencia"]] = chunks_md(out / v["md_local"])
            base.update(confrontar(o["frase"], chunks_cache[o["referencia"]]))
            base["confrontada"] = "sim"
        else:
            base.update({"estado": "aguardando_fonte", "score": "", "pagina_fonte": "", "trecho": "",
                         "motivo": "fonte nao convertida (sem OA localizado, download ou conversao pendente)", "confrontada": "nao"})
        confrontos.append(base)
    # contagens
    c = Counter()
    c["refs_total"] = len(refs); c["occ_total"] = len(occ)
    c["sem_doi"] = sum(1 for r in refs if not r["doi"])
    c["doi_valido"] = sum(1 for v in validacoes if v["doi_estado"].startswith("valido"))
    c["doi_invalido_ou_erro"] = sum(1 for v in validacoes if v["doi"] and not v["doi_estado"].startswith("valido"))
    c["oa_localizado"] = sum(1 for v in validacoes if v["oa_estado"] == "oa_localizado")
    c["baixado"] = sum(1 for v in validacoes if v["download_estado"] in ("baixado", "ja_existia"))
    c["convertido"] = sum(1 for v in validacoes if v["conversao_estado"] == "convertido")
    c["aguardando_pdf"] = c["refs_total"] - c["convertido"]
    c["occ_confrontadas"] = sum(1 for x in confrontos if x["confrontada"] == "sim")
    for x in confrontos: c["estado_" + x["estado"]] += 1
    # arquivos
    with open(out / "referencias.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["numero","primeiro_autor","ano","doi","pagina_inicio","ocorrencias","texto"]); w.writeheader(); w.writerows(refs)
    with open(out / "ocorrencias.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["referencia","pagina","secao","paragrafo_pagina","citacao","frase"]); w.writeheader(); w.writerows(occ)
    campos_v = ["numero","doi","doi_estado","titulo_api","ano_api","divergencia","retratacao","correcao","oa_estado","oa_url","oa_fonte","download_estado","pdf_local","pdf_bytes","pdf_sha256","conversao_estado","md_local","md_paginas","md_chars","cobertura","erros"]
    with open(out / "validacao_oa.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos_v); w.writeheader()
        for v in validacoes: w.writerow({k: v.get(k, "") for k in campos_v})
    with open(out / "confronto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["referencia","pagina_documento","citacao","frase","confrontada","estado","score","pagina_fonte","trecho","motivo"]); w.writeheader(); w.writerows(confrontos)
    resumo_fmt = inventariar_formatos(pdf, out)
    c["formatos_arquivos_inventariados"] = resumo_fmt["arquivos_inventariados"]
    c["formatos_imagens_embutidas_total"] = resumo_fmt["imagens_embutidas_total"]
    (out / "contagens.json").write_text(json.dumps(dict(c), ensure_ascii=False, indent=2), encoding="utf-8")
    trav = [v for v in validacoes if v["conversao_estado"] != "convertido"]
    linhas = [f"# Pipeline Mesa — {pdf.name}", "",
        f"- Páginas do documento: {coleta['paginas']}; referências na página {coleta['pagina_referencias']}.",
        f"- Referências: {c['refs_total']} | com DOI válido: {c['doi_valido']} | DOI inválido/erro: {c['doi_invalido_ou_erro']} | sem DOI: {c['sem_doi']} (soma = {c['doi_valido']+c['doi_invalido_ou_erro']+c['sem_doi']})",
        f"- OA localizado: {c['oa_localizado']} | PDF baixado: {c['baixado']} | convertido em MD: {c['convertido']} | aguardando PDF/conversão: {c['aguardando_pdf']} (convertido+aguardando = {c['convertido']+c['aguardando_pdf']})",
        f"- Ocorrências: {c['occ_total']} | confrontadas: {c['occ_confrontadas']} | aguardando fonte: {c['estado_aguardando_fonte']}",
        f"- Órfãs: citações sem referência {coleta['sem_ref'] or 'nenhuma'}; referências sem citação {coleta['sem_cit'] or 'nenhuma'}; ambíguas {len(coleta['ambiguas'])}.",
        "", "## Estados do confronto", ""]
    for k in sorted(c):
        if k.startswith("estado_"): linhas.append(f"- {k[7:]}: {c[k]}")
    linhas += ["", "## Travamentos por item (não convertido)", ""]
    for v in trav:
        linhas.append(f"- ref {v['numero']} doi={v['doi'] or '-'} doi_estado={v['doi_estado']} oa={v['oa_estado']} download={v['download_estado']} erros={v['erros'] or '-'}")
    linhas += ["", "## Limites", "",
        "- Sem IA generativa: confronto é triagem formal por sobreposição de termos/números/negação, não julgamento científico.",
        "- Figuras/tabelas não extraídas nesta etapa; MD guarda texto com marcador de página e declara isso.",
        "- PDF escaneado: cobertura parcial declarada; OCR só se ferramenta local estiver instalada (tesseract não verificado como presente).",
        "- PDFs e MD integrais ficam locais; não subir para repo público."]
    linhas += ["", secao_formatos_md(resumo_fmt)]
    (out / "relatorio.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(json.dumps(dict(c), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
