# Schema das saídas do pipeline

## referencias.csv
`numero, primeiro_autor, ano, doi, pagina_inicio, ocorrencias, texto`

## ocorrencias.csv
`referencia, pagina, secao, paragrafo_pagina, citacao, frase`

## validacao_oa.csv
`numero, doi, doi_estado, titulo_api, ano_api, divergencia, retratacao,
correcao, oa_estado, oa_url, oa_fonte, download_estado, pdf_local,
pdf_bytes, pdf_sha256, conversao_estado, md_local, md_paginas, md_chars,
cobertura, erros`

- `doi_estado`: `valido_crossref | valido_openalex | nao_encontrado_crossref | erro_crossref | sem_doi`
- `oa_estado`: `oa_localizado | oa_sem_pdf_direto | sem_oa_openalex | nao_procurado`
- `download_estado`: `baixado | ja_existia | falhou | nao_tentado | adiado_limite`
- `conversao_estado`: `convertido | falhou | nao_convertido`

## confronto.csv
`referencia, pagina_documento, citacao, frase, confrontada, estado, score,
pagina_fonte, trecho, motivo`

- `estado`: `consta_forte | consta_parcial | consta_diferente |
  nao_localizado | aguardando_fonte`
- `trecho` é curto, para conferência; MD integral fica local.

## contagens.json
Totais que devem fechar: DOI válido + inválido/erro + sem DOI = referências;
convertido + aguardando = referências; confrontadas + aguardando fonte =
ocorrências.

## formatos.csv / formatos.json
`arquivo, formato, categoria, suporte, imagens_total, paginas_com_imagem,
por_formato, paginas_texto_fraco, sinais, erros`

- `formatos.json`: `resumo` (arquivos inventariados, imagens por formato,
  documentos por formato, conversões vetoriais, `catalogo_cobertura` com
  suporte de todos os formatos imagem/documento/fórmula-tabela) + `arquivos`.
- Codificação em PDF: `image`→PDF-imagem-flate, `jpeg`→JPG, `jp2`→JPEG2000,
  `jbig2`→JBIG2, `ccitt`→CCITT, tipo `smask`→PDF-smask.
- Conversão vetorial: `convertido_svg|travamento_sem_libreoffice|
  travamento_conversao_falhou|nao_vetorial_legado`.
