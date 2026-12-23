#!/usr/bin/env python3
"""Entrada coletiva de referências da Mesa — prova determinística, sem IA e sem rede.

Recebe um documento inteiro (texto/Markdown) ou só o bloco de referências colado,
localiza a seção, separa as entradas, extrai DOI/ano/primeiro autor, deduplica e
devolve uma fila com estado por item. Não consulta Crossref/OpenAlex nem baixa PDF:
isso é a etapa seguinte, também por regra fixa, depois da aprovação em lote dela.
"""
import csv
import io
import json
import re
import sys
import unicodedata

HEADINGS = r"(refer[êe]ncias( bibliogr[áa]ficas)?|references|bibliografia|bibliography)"
STOP = r"(ap[êe]ndices?|anexos?|appendix|acknowledg|agradecimentos|notas? de rodap[ée])"
DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", re.I)
YEAR_RE = re.compile(r"\((\d{4})[a-z]?\)|\b(19|20)\d{2}\b")
NUMBERED_RE = re.compile(r"^\s*(?:\[\d+\]|\d+[.)])\s+")
APA_START_RE = re.compile(
    r"^\s*[A-ZÀ-ÖØ-Þ][\wÀ-ÿ'’-]+(?:\s+[A-ZÀ-ÖØ-Þ][\wÀ-ÿ'’-]+)*,\s*(?:[A-Z]\.\s*)+"
    r"|^\s*[A-ZÀ-ÖØ-Þ][\wÀ-ÿ'’-]+(?:\s+et al\.)?,?\s*\(\d{4}\)"
)


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def extract_block(text):
    """Se houver título de referências, fica só com a seção; senão usa o texto todo."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        clean = re.sub(r"[#*_:\s]+", " ", line).strip().lower()
        if re.fullmatch(HEADINGS, clean):
            start = i + 1
    if start is None:
        return text, False
    out = []
    for line in lines[start:]:
        clean = re.sub(r"[#*_:\s]+", " ", line).strip().lower()
        if re.fullmatch(STOP, clean):
            break
        out.append(line)
    return "\n".join(out), True


def split_entries(block):
    entries, current = [], []
    for raw in block.splitlines():
        line = raw.rstrip()
        if not line.strip():
            if current:
                entries.append(" ".join(current)); current = []
            continue
        starts = bool(NUMBERED_RE.match(line) or APA_START_RE.match(line))
        # linha indentada é continuação (hanging indent), nunca entrada nova
        if starts and current and not raw[:1].isspace():
            entries.append(" ".join(current)); current = [line.strip()]
        else:
            current.append(line.strip())
    if current:
        entries.append(" ".join(current))
    cleaned = []
    for e in entries:
        e = NUMBERED_RE.sub("", e)
        e = re.sub(r"(\w)-\s+(\w)", r"\1\2", e)          # palavra quebrada no fim da linha
        e = re.sub(r"(https?://doi\.org/|doi:\s*)", "", e, flags=re.I)
        e = re.sub(r"\s+", " ", e).strip(" .")
        if len(e) >= 15:
            cleaned.append(e)
    return cleaned


def parse_entry(text):
    m = DOI_RE.search(text.replace(" ", ""))
    doi = m.group(0).rstrip(").,;").lower() if m else None
    ym = YEAR_RE.search(text)
    year = None
    if ym:
        year = ym.group(1) or ym.group(0)
    author = re.split(r"[,(]", text)[0].strip()
    if doi:
        state = "pronta_com_doi"
    elif year:
        state = "sem_doi_conferir_metadado"
    else:
        state = "quebrada_sem_ano_revisar"
    return {"referencia": text, "doi": doi, "ano": year,
            "primeiro_autor": author, "estado": state}


def process(text):
    block, found_heading = extract_block(text)
    rows, seen = [], {}
    for entry in split_entries(block):
        row = parse_entry(entry)
        key = row["doi"] or norm(entry)[:120]
        if key in seen:
            row["estado"] = "duplicada"
            row["duplicada_de"] = seen[key]
        else:
            seen[key] = len(rows) + 1
            row["duplicada_de"] = None
        row["n"] = len(rows) + 1
        rows.append(row)
    counts = {}
    for r in rows:
        counts[r["estado"]] = counts.get(r["estado"], 0) + 1
    return {"secao_localizada": found_heading, "total": len(rows),
            "contagens": counts, "fila": rows}


if __name__ == "__main__":
    data = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    result = process(data)
    if "--csv" in sys.argv:
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=["n", "estado", "doi", "ano", "primeiro_autor", "referencia"])
        w.writeheader()
        for r in result["fila"]:
            w.writerow({k: r[k] for k in w.fieldnames})
        print(buf.getvalue())
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
