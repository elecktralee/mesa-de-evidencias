#!/usr/bin/env python3
"""Manutenção wiki própria. Somente biblioteca padrão, sem rede.
Gera index.md, acrescenta linha em log.md (append-only), lint de órfãs,
links quebrados e duplicatas por título, e lista contradições marcadas
manualmente com <!-- contradicao: ... -->. Nunca apaga nem mescla.
Uso: python3 manutencao_wiki.py PASTA [--escrever]
Sem --escrever, só relata (JSON).
"""
import argparse, json, re, sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

LINK_RE = re.compile(r'\[[^\]]*\]\(([^)]+)\)')
CONTRA_RE = re.compile(r'<!--\s*contradicao:\s*(.+?)\s*-->', re.I)

def scan(folder):
    root = Path(folder)
    files = sorted(p for p in root.rglob('*.md') if p.name not in ('index.md', 'log.md'))
    titles, links, contras = defaultdict(list), {}, []
    for p in files:
        text = p.read_text(encoding='utf-8', errors='replace')
        m = re.search(r'^#\s+(.+)$', text, re.M)
        titles[(m.group(1).strip().lower() if m else p.stem.lower())].append(str(p.relative_to(root)))
        links[str(p.relative_to(root))] = [t for t in LINK_RE.findall(text) if not t.startswith(('http', '#', 'mailto:'))]
        for c in CONTRA_RE.findall(text):
            contras.append({'arquivo': str(p.relative_to(root)), 'nota': c})
    linked = set()
    broken = []
    for src, targets in links.items():
        for t in targets:
            dest = (root / src).parent / t.split('#')[0]
            if dest.exists():
                try: linked.add(str(dest.resolve().relative_to(root.resolve())))
                except ValueError: pass
            else:
                broken.append({'de': src, 'para': t})
    orphans = [str(p.relative_to(root)) for p in files if str(p.relative_to(root)) not in linked]
    dupes = {k: v for k, v in titles.items() if len(v) > 1}
    return {'total_arquivos': len(files), 'orfas': orphans, 'links_quebrados': broken,
            'duplicatas_titulo': dupes, 'contradicoes_marcadas': contras,
            'arquivos': [str(p.relative_to(root)) for p in files]}

def write_outputs(folder, report):
    root = Path(folder)
    lines = ['# Índice', ''] + [f'- [{Path(a).stem}]({a})' for a in report['arquivos']]
    (root / 'index.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
    with open(root / 'log.md', 'a', encoding='utf-8') as f:
        f.write(f"- {stamp} manutencao: {report['total_arquivos']} arquivos, "
                f"{len(report['orfas'])} órfãs, {len(report['links_quebrados'])} links quebrados, "
                f"{len(report['contradicoes_marcadas'])} contradições marcadas\n")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('pasta'); ap.add_argument('--escrever', action='store_true')
    a = ap.parse_args(); report = scan(a.pasta)
    if a.escrever: write_outputs(a.pasta, report)
    print(json.dumps(report, ensure_ascii=False, indent=2)); return 0

if __name__ == '__main__':
    sys.exit(main())
