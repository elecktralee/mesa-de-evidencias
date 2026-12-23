# Teste determinístico da Mesa — PDF da enciclopédia

## Resultado

- PDF: `_PDF-_PROVA__E_rica_-_encyclopedia-4810957_1_3rxb.pdf`
- Páginas: 14
- Seção de referências localizada: página 11, título “References”.
- Referências separadas: 68 (números 1–68).
- Referências com DOI extraído: 56; sem DOI extraído: 12.
- Ocorrências de citação numérica ligadas no corpo: 167.
- Referências distintas citadas no corpo: 68.
- Citações sem referência correspondente: 0 (nenhuma).
- Referências sem citação numérica localizada: 0 (nenhuma).
- Faixas ambíguas pelo critério do script: 0.

Contagem fecha: 68 referências citadas + 0 sem citação localizada = 68 referências separadas.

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
