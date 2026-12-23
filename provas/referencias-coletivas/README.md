# Entrada coletiva de referências — prova sem IA (21/12/2026)

Pergunta da Érica: jogar um documento como o do QI do Prof. Aparecido na Mesa e
localizar o grupo de referências, ou colar só esse bloco no lugar de busca
coletiva. Resposta com prova, não só com promessa.

## O que a prova faz

`referencias_coletivas.py` roda local, sem IA, sem rede e sem token:

1. Se o texto tiver título de seção (Referências, References, Bibliografia),
   fica só com essa seção e para antes de Apêndices/Anexos. Sem título, trata
   o texto colado inteiro como bloco de referências.
2. Separa as entradas em formato APA (autor, iniciais, ano) e numerado
   (`1.` ou `[1]`), juntando linha quebrada e continuação indentada.
3. Extrai DOI, ano e primeiro autor de cada entrada.
4. Deduplica por DOI ou texto normalizado.
5. Devolve fila com estado por item: `pronta_com_doi`,
   `sem_doi_conferir_metadado`, `duplicada` ou `quebrada_sem_ano_revisar`.

## Prova rodada

Documento sintético em `fixture-documento-exemplo.md`, com corpo, seção de
referências e apêndice: seção localizada, 5 entradas separadas, 2 prontas com
DOI, 1 duplicada detectada, 1 livro sem DOI para conferir metadado e 1
referência quebrada marcada para revisão dela. Bloco numerado colado sem
título: 2 entradas separadas, 1 com DOI e 1 sem DOI.

## Limites honestos

- É prova isolada, ainda não está dentro da Mesa nem no repo público.
- Não consulta Crossref/OpenAlex, não baixa PDF e não cadastra no Zotero.
  Essas etapas vêm depois, também por regra fixa, com aprovação em lote dela.
- Referência muito quebrada não se resolve sozinha: sai marcada para revisão,
  sem inventar metadado. IA só entraria aí, se ela quiser, ou na auditoria
  de fidelidade depois.
