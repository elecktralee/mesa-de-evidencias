#!/usr/bin/env python3
"""Teste determinístico Mesa: referências, DOI e citações numéricas em PDF.
Sem IA. Requer pdftotext/pdfinfo (Poppler). Uso: teste_mesa.py arquivo.pdf pasta_saida
"""
import csv, re, subprocess, sys
from pathlib import Path
from collections import Counter, defaultdict

pdf=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
pages=int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1))

def clean(line):
    line=line.rstrip()
    # remove número de linha da prova à direita (coluna afastada)
    line=re.sub(r'\s{2,}\d{1,4}\s*$','',line)
    return line.strip()

page_lines=[]
for p in range(1,pages+1):
    txt=subprocess.check_output(['pdftotext','-layout','-f',str(p),'-l',str(p),str(pdf),'-'],text=True)
    lines=[clean(x) for x in txt.splitlines()]
    lines=[x for x in lines if x and 'https://doi.org/10.3390/xxxxx' not in x and not re.match(r'^Encyclopedia 2026',x)]
    page_lines.append(lines)

# localizar References
ref_start=None
for pi,lines in enumerate(page_lines):
    for li,line in enumerate(lines):
        if re.match(r'^(References|Referências|Bibliography|Bibliografia)\s*$',line,re.I):
            ref_start=(pi,li)
if not ref_start: raise SystemExit('Seção de referências não localizada')
rp,rl=ref_start

# referências numeradas até Disclaimer
refs=[]; cur=None
for pi in range(rp,pages):
    lines=page_lines[pi][rl+1:] if pi==rp else page_lines[pi]
    for line in lines:
        if line.startswith('Disclaimer/Publisher'):
            if cur: refs.append(cur); cur=None
            break
        m=re.match(r'^(\d{1,3})\.\s+(.*)',line)
        # só abre item se for o próximo número esperado; evita página final virar referência
        if m and int(m.group(1))==(refs[-1]['numero']+1 if refs else 1) or (m and cur and int(m.group(1))==cur['numero']+1):
            if cur: refs.append(cur)
            cur={'numero':int(m.group(1)),'pagina_inicio':pi+1,'texto':m.group(2)}
        elif cur:
            cur['texto']+=' '+line
    if cur is None and pi>rp: break
if cur: refs.append(cur)

doi_re=re.compile(r'10\.\d{4,9}/[^\s]+',re.I)
for r in refs:
    r['texto']=re.sub(r'\s+',' ',r['texto']).strip()
    # junta DOI quebrado por hífen/espaço comum na extração
    t=re.sub(r'(10\.\d{4,9}/[^\s]*?)-\s+([A-Za-z0-9])',r'\1-\2',r['texto'])
    ds=[]
    for d in doi_re.findall(t):
        d=d.rstrip('.,;)')
        if d.lower()!='10.3390/xxxxx' and d not in ds: ds.append(d)
    r['doi']='; '.join(ds)
    y=re.search(r'\b(18|19|20)\d{2}\b',r['texto'])
    r['ano']=y.group(0) if y else ''
    r['primeiro_autor']=r['texto'].split(',')[0].strip()

# corpo: parágrafos aproximados por linhas agrupadas; seção = último título numerado/heading curto
heading_re=re.compile(r'^(\d+(?:\.\d+)*\.?\s+[A-Z][A-Za-z ,\-:]{2,80}|Definition|Abstract|Keywords.*|Introduction|Conclusions?|Discussion|Methods?|Results?)$')
occ=[]; cited=set(); ambiguous=[]
for pi in range(0,rp+1):
    lines=page_lines[pi][:rl] if pi==rp else page_lines[pi]
    section=''; para=[]; para_no=0
    def flush():
        global para_no
        if not para: return
        para_no+=1
        text=re.sub(r'\s+',' ',' '.join(para)).strip()
        # frases simples
        sentences=re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])',text)
        for sent in sentences:
            for m in re.finditer(r'\[([0-9,\-–\s]+)\]',sent):
                raw=m.group(1).strip()
                if not re.fullmatch(r'[0-9,\-–\s]+',raw): continue
                nums=[]
                for part in raw.split(','):
                    part=part.strip()
                    mm=re.fullmatch(r'(\d+)\s*[-–]\s*(\d+)',part)
                    if mm:
                        a,b=map(int,mm.groups())
                        if b-a>50: ambiguous.append((pi+1,raw,sent)); continue
                        nums += list(range(a,b+1))
                    elif part.isdigit(): nums.append(int(part))
                for n in nums:
                    cited.add(n)
                    occ.append({'referencia':n,'pagina':pi+1,'secao':section,'paragrafo_pagina':para_no,'citacao':f'[{raw}]','frase':sent.strip()})
        para.clear()
    for line in lines:
        if heading_re.match(line) and len(line)<100:
            flush(); section=line; continue
        if len(line)<3: continue
        para.append(line)
        # fim provável de parágrafo: linha curta terminando pontuação e próxima desconhecida; usa pontuação final + linha <75
        if len(line)<75 and re.search(r'[.!?]\s*(\[[0-9,\-–\s]+\])?\s*$',line):
            flush()
    flush()

ref_nums={r['numero'] for r in refs}
sem_ref=sorted(cited-ref_nums)
sem_cit=sorted(ref_nums-cited)
counts=Counter(o['referencia'] for o in occ)
for r in refs: r['ocorrencias']=counts[r['numero']]

with open(out/'referencias.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['numero','primeiro_autor','ano','doi','pagina_inicio','ocorrencias','texto']); w.writeheader(); w.writerows(refs)
with open(out/'ocorrencias.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['referencia','pagina','secao','paragrafo_pagina','citacao','frase']); w.writeheader(); w.writerows(occ)

with open(out/'orfas.md','w',encoding='utf-8') as f:
    f.write('# Órfãs e ambíguas\n\n')
    f.write(f'## Citações no corpo sem referência correspondente ({len(sem_ref)})\n\n')
    f.write(', '.join(map(str,sem_ref)) or 'Nenhuma.')
    f.write(f'\n\n## Referências sem citação numérica localizada no corpo ({len(sem_cit)})\n\n')
    for n in sem_cit:
        r=next(x for x in refs if x['numero']==n); f.write(f"- [{n}] {r['texto']}\n")
    f.write(f'\n## Ambíguas ({len(ambiguous)})\n\n')
    if ambiguous:
        for p,raw,s in ambiguous: f.write(f'- p. {p} [{raw}] {s}\n')
    else: f.write('Nenhuma faixa ambígua pelo critério do script. Citações autor-ano sem número não foram ligadas.\n')

with_doi=sum(bool(r['doi']) for r in refs)
report=f'''# Teste determinístico da Mesa — PDF da enciclopédia

## Resultado

- PDF: `{pdf.name}`
- Páginas: {pages}
- Seção de referências localizada: página {rp+1}, título “References”.
- Referências separadas: {len(refs)} (números {min(ref_nums)}–{max(ref_nums)}).
- Referências com DOI extraído: {with_doi}; sem DOI extraído: {len(refs)-with_doi}.
- Ocorrências de citação numérica ligadas no corpo: {len(occ)}.
- Referências distintas citadas no corpo: {len(cited & ref_nums)}.
- Citações sem referência correspondente: {len(sem_ref)} ({', '.join(map(str,sem_ref)) or 'nenhuma'}).
- Referências sem citação numérica localizada: {len(sem_cit)} ({', '.join(map(str,sem_cit)) or 'nenhuma'}).
- Faixas ambíguas pelo critério do script: {len(ambiguous)}.

Contagem fecha: {len(cited & ref_nums)} referências citadas + {len(sem_cit)} sem citação localizada = {len(refs)} referências separadas.

## Método sem IA

1. `pdfinfo` contou páginas.
2. `pdftotext -layout`, página a página, extraiu texto localmente.
3. Script próprio removeu cabeçalho com DOI placeholder `10.3390/xxxxx` e números de linha da prova.
4. Localizou título exato de referências, separou itens numerados até o Disclaimer e extraiu DOI por padrão `10.xxxx/...`.
5. No corpo, reconheceu citações numéricas entre colchetes, incluindo listas e faixas, e registrou página, última seção detectada, parágrafo aproximado na página e frase.
6. Cruzou números citados com números da lista.

## Arquivos

- `referencias.csv`: número, primeiro autor, ano, DOI, página inicial, ocorrências e texto.
- `ocorrencias.csv`: referência, página, seção, parágrafo aproximado, citação e frase.
- `orfas.md`: sem ligação e ambíguas.
- `teste_mesa.py`: script reutilizável.

## Limites e não conferido

- Extração é do texto embutido no PDF, sem OCR e sem leitura visual de figuras, tabelas ou fórmulas.
- Parágrafo é aproximado por agrupamento de linhas; página e frase são mais confiáveis que o número do parágrafo.
- Seção é o último título detectado por padrão; título fora do padrão pode deixar seção vazia ou anterior.
- DOI quebrado na quebra de linha pode sair incompleto; DOI não foi validado no Crossref.
- Citação autor-ano sem número, nota de rodapé e menção narrativa sem colchetes não entram na ligação.
- Referência “sem citação localizada” significa sem citação numérica detectada, não prova de ausência absoluta no documento.
- Fidelidade científica das afirmações não foi julgada; este teste prova localização e ligação, não sustentação.
'''
(out/'relatorio.md').write_text(report,encoding='utf-8')
print(report)
