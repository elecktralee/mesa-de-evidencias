# Fase 1 — teste do núcleo determinístico

Teste executado localmente em Node extraindo as funções puras de `app.html` (sem DOM, sem rede, sem IA).

## Fixture sintética

Documento com 3 referências, 2 com DOI, citações `[1]`, `Silva (2020)`, órfã `[9]` e faixa `[1-2]`.

Resultado: `{"refs":3,"comDoi":2,"occ":4,"citadas":2,"orfasCorpo":1,"orfasRefs":1,"dups":0}`

## Busca local

Fonte com marcador `<!-- página 7 -->`, busca sem acento por `autoeficacia`: 1 trecho, página 7, seção detectada, parágrafo 2.

## Triagem

Frase com número 250 contra trecho com mesmo número e marcador de página 4: estado `consta forte`, página 4.

## Importação de candidato

Bloco estruturado com título, DOI, ano, perna `seminal` e prova: importado com perna e prova preservadas.

## DOI em lote

Dois DOI soltos viram 2 itens de referência.

## Prova mobile

Estática declarada: viewport presente, botões mínimos de 48px, navegação inferior de polegar, inputs em 16px, layout em grade responsiva. Aceite final é toque real no aparelho da Érica. Sem screenshot emulado nesta entrega.

## Limites

PDF no navegador é tentativa local de texto simples; PDF escaneado ou complexo pode falhar e pede texto/OCR colado ou Markdown da Escrivaninha. OCR não roda embutido na Fase 1. Zotero, CAPES, Scopus e APIs de IA não estão conectados; fila é exportável e pacote de executor é copiável.
