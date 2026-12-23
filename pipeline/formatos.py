#!/usr/bin/env python3
"""Inventário e cobertura de formatos da Mesa — detecção honesta, sem fingir conversão.

Categorias: imagem/figura, documento, fórmula/tabela.
Detecção por magic bytes + conteúdo ZIP/XML quando aplicável; em PDF, inventário
de imagens embutidas via `pdfimages -list` (Poppler) e densidade de texto por
página via `pdftotext` para classificar texto/escaneado/misto.

Conversão vetorial EMF/WMF/EPS/PS -> SVG/PNG só é tentada se LibreOffice
(`soffice`) estiver instalado; sem ferramenta ou com falha, o estado é
travamento declarado, nunca sucesso presumido. EMF dentro de DOCX aparece no
inventário do ZIP; EMF já rasterizado dentro de PDF não é mais EMF — aparece
como imagem raster (flate/jpeg/ccitt/jp2/jbig2) e a cobertura declara isso.
"""
import re, shutil, subprocess, zipfile
from collections import Counter
from pathlib import Path

# formato -> (categoria, suporte, observacao)
CATALOGO = {
    # imagem/figura
    "EMF": ("imagem", "inventario+conversao_libreoffice", "vetorial Windows; converter p/ SVG/PNG e guardar original+legenda+pagina"),
    "WMF": ("imagem", "inventario+conversao_libreoffice", "vetorial Windows antigo; idem EMF"),
    "EPS": ("imagem", "inventario+conversao_libreoffice", "vetorial publicacao; idem"),
    "PS": ("imagem", "inventario+conversao_libreoffice", "PostScript; idem"),
    "SVG": ("imagem", "inventario", "vetorial web; embutir como arquivo, conferir texto/fonte"),
    "PNG": ("imagem", "inventario", "raster; guardar arquivo+legenda+pagina"),
    "JPG": ("imagem", "inventario", "raster JPEG; idem"),
    "TIFF": ("imagem", "inventario", "raster publicacao/escaneado; OCR se for texto"),
    "GIF": ("imagem", "inventario", "raster; conferir animacao/quadros"),
    "BMP": ("imagem", "inventario", "raster sem compressao"),
    "WebP": ("imagem", "inventario", "raster web"),
    "JPEG2000": ("imagem", "inventario_pdf", "compressao em PDF (enc jp2); extrair recorte, nao presumir texto"),
    "JBIG2": ("imagem", "inventario_pdf", "compressao bilevel em PDF (enc jbig2); risco de glifo trocado, conferir original"),
    "CCITT": ("imagem", "inventario_pdf", "fax/escaneado P&B em PDF (enc ccitt); OCR necessario se sem camada de texto"),
    "PDF-imagem-flate": ("imagem", "inventario_pdf", "raster generico em PDF (enc image/Flate); pode ser formula/figura rasterizada, incl. EMF ja rasterizado"),
    "PDF-smask": ("imagem", "inventario_pdf", "mascara de transparencia em PDF; nao e figura sozinha"),
    # documento
    "PDF-texto": ("documento", "pipeline", "texto extraivel; coleta+conversao MD com pagina"),
    "PDF-escaneado": ("documento", "cobertura_parcial", "pouco texto extraivel; OCR local necessario, nao fingir leitura integral"),
    "PDF-misto": ("documento", "pipeline+cobertura_parcial", "parte texto, parte imagem; declarar paginas fracas"),
    "DOCX": ("documento", "inventario_zip", "detectar/inventariar midia embutida (EMF/WMF/PNG...); conversao nao integrada ao pipeline"),
    "ODT": ("documento", "inventario_zip", "idem DOCX"),
    "LaTeX": ("documento", "inventario", "fonte .tex; formulas preservadas como texto, conversao nao integrada"),
    "XML-JATS": ("documento", "inventario", "artigo estruturado; secoes/refs/formulas enderecaveis, conversao nao integrada"),
    "HTML": ("documento", "inventario", "pagina/artigo web; guardar origem+data, conversao nao integrada"),
    "EPUB": ("documento", "inventario_zip", "livro/artigo; inventariar capitulos/midia, conversao nao integrada"),
    "MD": ("documento", "pipeline", "Markdown; busca local e confronto"),
    # formula/tabela
    "MathML": ("formula_tabela", "inventario", "formula estruturada em XML/HTML; preservar ao lado da leitura"),
    "LaTeX-formula": ("formula_tabela", "inventario", "formula em fonte LaTeX/MathJax; preservar literal"),
    "imagem-formula": ("formula_tabela", "inventario", "formula como imagem (EMF/raster); recorte+pagina obrigatorios, leitura nao presumida"),
    "tabela-desenhada": ("formula_tabela", "sinal_textual", "tabela por linhas/posicao; MD/CSV so com conferencia, recorte sempre"),
    "tabela-imagem": ("formula_tabela", "sinal_textual", "tabela como imagem; OCR/recorte, valores nao presumidos"),
    "planilha-suplementar": ("formula_tabela", "inventario", "XLSX/ODS/CSV/TSV suplementar; inventariar abas/colunas, nao misturar ao texto"),
}

EXT_FORMATO = {
    ".emf": "EMF", ".wmf": "WMF", ".eps": "EPS", ".ps": "PS", ".svg": "SVG",
    ".png": "PNG", ".jpg": "JPG", ".jpeg": "JPG", ".tif": "TIFF", ".tiff": "TIFF",
    ".gif": "GIF", ".bmp": "BMP", ".webp": "WebP", ".jp2": "JPEG2000",
    ".docx": "DOCX", ".odt": "ODT", ".tex": "LaTeX", ".html": "HTML", ".htm": "HTML",
    ".epub": "EPUB", ".md": "MD", ".markdown": "MD",
    ".xlsx": "planilha-suplementar", ".ods": "planilha-suplementar",
    ".csv": "planilha-suplementar", ".tsv": "planilha-suplementar",
}

def detectar_formato(path):
    """Formato por magic bytes; extensao so como desempate. Retorna nome do catalogo ou 'desconhecido'."""
    p = Path(path)
    try:
        head = p.read_bytes()[:4096]
    except Exception:
        return "desconhecido"
    if head.startswith(b"%PDF"):
        return "PDF-texto"  # refinado por inventario_pdf
    if head.startswith(b"\x89PNG"):
        return "PNG"
    if head.startswith(b"\xff\xd8\xff"):
        return "JPG"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "GIF"
    if head.startswith(b"BM"):
        return "BMP"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "WebP"
    if head[:4] in (b"II*\x00", b"MM\x00*"):
        return "TIFF"
    if head[:4] == b"\x00\x00\x00\x0c" and b"ftypjp2" in head[:32]:
        return "JPEG2000"
    # EMF: EMR_HEADER type=1 e assinatura ' EMF' no offset 40
    if len(head) > 44 and head[:4] == b"\x01\x00\x00\x00" and head[40:44] == b" EMF":
        return "EMF"
    # WMF placeable ou standard
    if head[:4] == b"\xd7\xcd\xc6\x9a" or head[:4] in (b"\x01\x00\x09\x00", b"\x02\x00\x09\x00"):
        return "WMF"
    if head.startswith(b"%!PS"):
        return "EPS" if b"EPSF" in head[:200] else "PS"
    if head[:2] == b"PK":
        return _formato_zip(p)
    txt = head.decode("utf-8", "replace").lstrip("\ufeff \t\r\n")
    low = txt.lower()
    if "<svg" in low[:1000]:
        return "SVG"
    if low.startswith("<!doctype html") or "<html" in low[:1000]:
        return "HTML"
    if low.startswith("<?xml") or "<article" in low[:2000]:
        if "<math" in low:
            return "MathML"
        return "XML-JATS"
    if "\\documentclass" in txt or "\\begin{document}" in txt:
        return "LaTeX"
    return EXT_FORMATO.get(p.suffix.lower(), "desconhecido")

def _formato_zip(p):
    try:
        with zipfile.ZipFile(p) as z:
            names = z.namelist()
            if "word/document.xml" in names:
                return "DOCX"
            if any(n.startswith("xl/worksheets/") for n in names):
                return "planilha-suplementar"
            if "mimetype" in names:
                mt = z.read("mimetype").decode("utf-8", "replace")
                if "opendocument.text" in mt:
                    return "ODT"
                if "opendocument.spreadsheet" in mt:
                    return "planilha-suplementar"
                if "epub" in mt:
                    return "EPUB"
            if any(n.endswith(".opf") for n in names):
                return "EPUB"
    except Exception:
        pass
    return EXT_FORMATO.get(p.suffix.lower(), "desconhecido")

def midia_embutida_zip(path):
    """Inventaria midia dentro de DOCX/ODT/EPUB: {formato: contagem}. EMF aqui ainda e EMF."""
    out = Counter()
    try:
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                f = EXT_FORMATO.get(Path(n).suffix.lower())
                if f and CATALOGO.get(f, ("",))[0] == "imagem":
                    out[f] += 1
    except Exception:
        pass
    return dict(out)

ENC_PDF = {"image": "PDF-imagem-flate", "jpeg": "JPG", "jp2": "JPEG2000",
           "jbig2": "JBIG2", "ccitt": "CCITT", "jpx": "JPEG2000"}

def inventario_pdf(path):
    """Imagens embutidas + densidade de texto. Sem pdfimages/pdftotext: travamento declarado."""
    p = Path(path)
    inv = {"arquivo": p.name, "formato_documento": "PDF-texto", "paginas": 0,
           "imagens_total": 0, "paginas_com_imagem": 0, "por_formato": {},
           "paginas_texto_fraco": [], "sinais": {}, "erros": []}
    if not shutil.which("pdfimages") or not shutil.which("pdftotext") or not shutil.which("pdfinfo"):
        inv["erros"].append("poppler ausente (pdfinfo/pdftotext/pdfimages)")
        return inv
    try:
        info = subprocess.check_output(["pdfinfo", str(p)], text=True, errors="replace")
        inv["paginas"] = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    except Exception as e:
        inv["erros"].append(f"pdfinfo: {e}")
        return inv
    por_formato, pag_img = Counter(), set()
    try:
        out = subprocess.check_output(["pdfimages", "-list", str(p)], text=True, errors="replace")
        for line in out.splitlines()[2:]:
            parts = line.split()
            if len(parts) < 9 or not parts[0].isdigit():
                continue
            pagina, tipo, enc = int(parts[0]), parts[2], parts[8].lower()
            inv["imagens_total"] += 1
            pag_img.add(pagina)
            if tipo == "smask":
                por_formato["PDF-smask"] += 1
            else:
                por_formato[ENC_PDF.get(enc, f"PDF-enc-{enc}")] += 1
    except Exception as e:
        inv["erros"].append(f"pdfimages: {e}")
    inv["por_formato"] = dict(por_formato)
    inv["paginas_com_imagem"] = len(pag_img)
    # densidade de texto + sinais formula/tabela
    fracas, sinais = [], Counter()
    for pg in range(1, inv["paginas"] + 1):
        try:
            txt = subprocess.check_output(
                ["pdftotext", "-layout", "-f", str(pg), "-l", str(pg), str(p), "-"],
                text=True, errors="replace")
        except Exception:
            txt = ""
        if len(txt.strip()) < 200:
            fracas.append(pg)
        sinais["mencoes_figura"] += len(re.findall(r"\b(Fig\.|Figure|Figura)\s*\d", txt))
        sinais["mencoes_tabela"] += len(re.findall(r"\b(Table|Tabela)\s*\d", txt))
        sinais["mencoes_equacao"] += len(re.findall(r"\b(Eq\.|Equation|Equa[cç][aã]o)\s*\(?\d", txt, re.I))
    inv["paginas_texto_fraco"] = fracas
    inv["sinais"] = {k: v for k, v in sinais.items() if v}
    if inv["paginas"] and len(fracas) == inv["paginas"]:
        inv["formato_documento"] = "PDF-escaneado"
    elif fracas:
        inv["formato_documento"] = "PDF-misto"
    return inv

def inventario_arquivo(path):
    """Linha de inventario: formato, categoria, suporte, detalhe (midia/pdf), erros."""
    p = Path(path)
    fmt = detectar_formato(p)
    detalhe, erros = {}, []
    if fmt.startswith("PDF"):
        inv = inventario_pdf(p)
        fmt = inv["formato_documento"]
        detalhe = {k: inv[k] for k in ("paginas", "imagens_total", "paginas_com_imagem",
                                        "por_formato", "paginas_texto_fraco", "sinais")}
        erros = inv["erros"]
    elif fmt in ("DOCX", "ODT", "EPUB"):
        detalhe = {"midia_embutida": midia_embutida_zip(p)}
    cat, suporte, obs = CATALOGO.get(fmt, ("desconhecido", "sem_suporte", "formato nao catalogado"))
    return {"arquivo": p.name, "formato": fmt, "categoria": cat, "suporte": suporte,
            "observacao": obs, "detalhe": detalhe, "erros": erros}

def converter_vetorial(path, outdir, alvo="svg"):
    """EMF/WMF/EPS/PS -> SVG/PNG via LibreOffice, se existir. Retorna estado honesto."""
    p, outdir = Path(path), Path(outdir)
    fmt = detectar_formato(p)
    if fmt not in ("EMF", "WMF", "EPS", "PS"):
        return {"arquivo": p.name, "formato": fmt, "estado": "nao_vetorial_legado", "saida": ""}
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return {"arquivo": p.name, "formato": fmt, "estado": "travamento_sem_libreoffice", "saida": ""}
    outdir.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run([soffice, "--headless", "--convert-to", alvo, "--outdir", str(outdir), str(p)],
                           capture_output=True, text=True, timeout=120)
        saida = outdir / (p.stem + "." + alvo)
        if saida.exists() and saida.stat().st_size > 0:
            return {"arquivo": p.name, "formato": fmt, "estado": f"convertido_{alvo}",
                    "saida": saida.name, "bytes": saida.stat().st_size}
        return {"arquivo": p.name, "formato": fmt, "estado": "travamento_conversao_falhou",
                "saida": "", "erro": (r.stderr or r.stdout or "")[-300:]}
    except Exception as e:
        return {"arquivo": p.name, "formato": fmt, "estado": "travamento_conversao_falhou",
                "saida": "", "erro": f"{type(e).__name__}: {e}"}

def cobertura_catalogo():
    """Tabela de cobertura de todos os formatos pedidos: categoria/suporte/observacao."""
    return [{"formato": f, "categoria": c, "suporte": s, "observacao": o}
            for f, (c, s, o) in CATALOGO.items()]
