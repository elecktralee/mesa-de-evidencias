#!/usr/bin/env python3
"""Busca local tipo Aquitador para a Mesa. Somente biblioteca padrão.
Indexa Markdown de uma pasta e devolve artigo, página (se houver marcador
<!-- pagina: N --> ou [p. N]), seção, parágrafo e trecho. Sem IA, sem rede.
Uso: python3 busca_local.py PASTA "frase ou termo" [--numero]
"""
import argparse, json, re, sys, unicodedata
from pathlib import Path

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if not unicodedata.combining(c))

PAGE_RE = re.compile(r'(?:<!--\s*pagina:\s*(\d+)\s*-->|\[p\.\s*(\d+)\])', re.I)
HEAD_RE = re.compile(r'^(#{1,6})\s+(.+)$')

def blocks(text):
    page, section, para = None, '', 0
    for raw in text.split('\n\n'):
        chunk = raw.strip()
        if not chunk:
            continue
        for m in PAGE_RE.finditer(chunk):
            page = int(m.group(1) or m.group(2))
        lines = []
        for line in chunk.splitlines():
            hm = HEAD_RE.match(line.strip())
            if hm:
                section = hm.group(2).strip()
            else:
                lines.append(line)
        para += 1
        clean = PAGE_RE.sub('', '\n'.join(lines)).strip()
        if clean:
            yield {'pagina': page, 'secao': section, 'paragrafo': para, 'trecho': ' '.join(clean.split())}

def search(folder, query, numero=False):
    q = norm(query)
    hits = []
    for path in sorted(Path(folder).rglob('*.md')):
        text = path.read_text(encoding='utf-8', errors='replace')
        for b in blocks(text):
            hay = norm(b['trecho'])
            if numero:
                nums = re.findall(r'\d+(?:[.,]\d+)?', b['trecho'])
                if query.replace(',', '.') not in [n.replace(',', '.') for n in nums]:
                    continue
            elif q not in hay:
                continue
            hits.append({'artigo': str(path.relative_to(folder)), **b})
    return hits

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta'); ap.add_argument('consulta')
    ap.add_argument('--numero', action='store_true')
    a = ap.parse_args()
    hits = search(a.pasta, a.consulta, a.numero)
    print(json.dumps({'consulta': a.consulta, 'total': len(hits), 'resultados': hits}, ensure_ascii=False, indent=2))
    return 0 if hits else 1

if __name__ == '__main__':
    sys.exit(main())
