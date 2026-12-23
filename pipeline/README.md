# Pipeline Mesa — determinístico, sem IA generativa

Pipeline real, não interface: documento PDF entra, referências e ocorrências
são coletadas, DOI é validado, PDF open access é procurado e
baixado, convertido localmente em Markdown com marcador de página, e cada
ocorrência ligada a fonte convertida é confrontada por triagem formal.

## Uso

```bash
python3 pipeline/mesa_pipeline.py documento.pdf pasta_saida_local
python3 pipeline/mesa_pipeline.py documento.pdf pasta_saida_local --sem-rede
UNPAYWALL_EMAIL=voce@instituicao.br python3 pipeline/mesa_pipeline.py documento.pdf pasta_saida_local
python3 pipeline/tests/test_pipeline.py
```

Requer Python 3.10+, `pdfinfo`/`pdftotext` (Poppler). OCR de PDF escaneado
só acontece se ferramenta local (ex.: tesseract/ocrmypdf) estiver instalada e
for integrada; sem isso, cobertura parcial é declarada, nunca fingida.

## Etapas

1. Coleta: seção de referências, itens numerados, DOI, ocorrências numéricas
   no corpo com página/seção/parágrafo aproximado/frase, órfãs dos dois lados.
2. Validação: Crossref e OpenAlex com cache local em `cache_api/`;
   divergência título/ano, retratação (`is_retracted`) e correção registrados.
3. OA: OpenAlex (best/locations OA), Europe PMC e Unpaywall
   opcional. Baixa só URL indicada como open access, tenta locais alternativos,
   valida `%PDF`, guarda bytes e SHA-256.
4. Conversão: `pdftotext -layout` página a página para Markdown local com
   `<!-- pagina: N -->`. Figuras/tabelas não são extraídas nesta etapa e o
   cabeçalho do MD declara isso; recorte original continua no PDF local.
5. Confronto formal: sobreposição de termos, números e negação entre frase
   citada e trechos da fonte. Estados: `consta_forte`, `consta_parcial`,
   `consta_diferente`, `nao_localizado`, `aguardando_fonte`. É triagem,
   não julgamento científico; caso difícil sobe para IA/pesquisadora depois.
6. Relatório: contagens que fecham e travamento por item.

## Saídas locais (não subir integrais para repo público)

- `referencias.csv`, `ocorrencias.csv`, `validacao_oa.csv`, `confronto.csv`
- `contagens.json`, `relatorio.md`
- `fontes_pdf/`, `fontes_md/`, `cache_api/` — locais, podem conter texto
  protegido; repo público recebe só código, schema e relatório agregado.

## Schema

Ver `schema.md`. Relatório agregado do caso enciclopédia:
`relatorio-enciclopedia-agregado.md`.

## Formatos e cobertura (`formatos.py`)

Inventário determinístico de formatos em três categorias, com suporte
declarado por formato em `formatos.json` (`catalogo_cobertura`) e
`formatos.csv`:

- Imagem/figura: EMF, WMF, EPS, PS, SVG, PNG, JPG, TIFF, GIF, BMP, WebP,
  JPEG2000, JBIG2, CCITT (+ raster/máscara embutidos em PDF).
- Documento: PDF texto/escaneado/misto, DOCX, ODT, LaTeX, XML JATS, HTML,
  EPUB, MD.
- Fórmula/tabela: MathML, LaTeX, imagem de fórmula, tabela desenhada,
  tabela-imagem, planilha suplementar (XLSX/ODS/CSV/TSV).

Detecção por magic bytes e conteúdo ZIP/XML; mídia embutida em DOCX/ODT/EPUB
é inventariada (EMF dentro de DOCX ainda é EMF). Em PDF, `pdfimages -list`
conta imagens por codificação e a densidade de texto por página classifica
texto/escaneado/misto. EMF/WMF/EPS/PS soltos em `entrada/` são convertidos
para SVG via LibreOffice se instalado; sem ferramenta ou com falha, o estado
é travamento declarado. EMF já rasterizado dentro de PDF não é mais EMF:
aparece como imagem raster e exige recorte+página, sem leitura presumida.
DOCX/ODT/EPUB/HTML/JATS/LaTeX têm detecção/inventário; conversão integral
desses formatos ainda não está integrada ao pipeline.

```bash
# só inventário de formatos, sem rede/download
python3 pipeline/mesa_pipeline.py documento.pdf pasta_saida_local --inventario-formatos
```
