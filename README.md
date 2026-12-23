# Mesa de Evidências

Interface para organizar os passos depois da conversão de artigos: referência, evidência localizada, auditoria e mapa, sem transformar a Escrivaninha em outra coisa. A Escrivaninha continua sendo a ferramenta de conversão de texto; a Mesa recebe Markdown e figuras e organiza o trabalho com fontes.

## Ponto de partida

A Mesa parte de um trabalho com fontes. Pode ser texto que já existe e precisa de verificação, tema ainda sem texto completo ou biblioteca que vai crescer. Entrada por PDF, DOI, título ou link, com deduplicação, fila de aprovação do Zotero e conversão pelo mesmo motor da Escrivaninha.

## Princípio

Quanto menos IA no processo, mais economia de token para quando houver IA no processo.

Busca, inventário, deduplicação, lint, localização e contagens são determinísticos e locais. Antes de qualquer IA, a Mesa faz busca local tipo Aquitador e devolve onde consta, onde não consta e onde consta diferente, com artigo, página, seção, parágrafo e trecho. IA só entra no julgamento que exige leitura e interpretação, sobre trechos já localizados.

## Pipeline real (caso enciclopédia)

- `pipeline/mesa_pipeline.py` — pipeline determinístico sem IA generativa: coleta referências/ocorrências/órfãs, valida DOI (Crossref/OpenAlex, cache local), procura e baixa só PDF open access (OpenAlex/Europe PMC/Unpaywall opcional), converte localmente em Markdown com marcador de página e confronta ocorrências por triagem formal.
- `pipeline/README.md` e `pipeline/schema.md` — uso e schema das saídas.
- `pipeline/relatorio-enciclopedia-agregado.md` — contagens do caso real: 68 referências, 53 DOI válidos, 19 OA localizados, 14 convertidos, 167 ocorrências, 25 confrontadas. PDFs e Markdown integrais ficam locais, fora do repo público.

## Fase 1 real

- `app.html` — aplicativo local no navegador, mobile primeiro: entrada de documento/bloco/DOI, coleta determinística de referências e ocorrências, órfãs, descoberta nas quatro pernas com prompt padronizado e pontes externas oficiais em nova aba, importação de candidatos CSV/BibTeX/RIS/bloco, fila Zotero exportável CSV/BibTeX, busca local em Markdown, triagem sem IA, executores tipo T3 fora do T3 com pacote copiável, estado salvo no navegador e exportação JSON/MD.
- `docs/offline-futuro.md` — base local-first da Fase 1 e desenho futuro do pacote praia/N.O.M.A.D., sem prometer offline completo agora.
- `provas/fase1-teste.md` — teste do núcleo determinístico e limites declarados.

Zotero, CAPES, Scopus e APIs de IA não estão conectados na Fase 1. O que é de fora entra por ponte externa com link direto oficial, prompt padronizado e importação. OCR não roda embutido; texto OCR colado/importado é aceito com cobertura declarada.

## Interface em funil (`mesa.html`)

Nova interface, uma etapa por aba, com o funil no topo (quantos entraram, quantos restam). Segue o `DESIGN.md`. O `app.html` da Fase 1 continua como está.

- Etapas: Entrada, Conferência bibliográfica, Núcleo, Cadastro, PDF para Markdown (índice e destaques), Texto integral, Casos difíceis, Decisão, Exportação.
- Cada referência vai primeiro à Crossref (pelo navegador); só o registro encontrado é comparado com o texto escrito. DOI que leva a outro trabalho aparece como "divergente"; sem registro aparece como "não localizada", nunca "falsa".
- Núcleo: janela de 5 anos contra a meta de 60%, revistas, seminal com três estados (seminal confirmado exige prova escrita) e contraponto.
- `✦` marca tudo que usa IA. Nas telas com ✦: copiar prompt para IA paga e campo para colar a resposta, que só entra na ficha quando confirmada. A página não chama IA nem guarda chave.
- Texto integral de terceiros fica no IndexedDB do aparelho. Estado no `localStorage`.
- `js/nucleo.js` é o núcleo determinístico copiado do `app.html`, sem mudança de lógica. `tests/smoke_mesa.py` roda o fluxo com a Crossref simulada.

Ainda não feito: extração de figuras, tabelas e fórmulas (cobertura por formato continua em `pipeline/formatos.py`), aviso de retratação além do que a Crossref traz, prova automática de seminal, motor de perguntas com ordem aprendida, camada de estudo e executores que rodem sem copiar e colar.

## O que há neste repositório

- `docs/especificacao-uma-pagina.md` — especificação da Mesa.
- `docs/mesa-para-albert.md` — mensagem corrigida de apresentação.
- `docs/plano-real-completo.md` — plano para sair do protótipo, com adendos de referências coletivas, processo inicial sem IA e integração triagem sem IA × julgamento com IA (adendo 27).
- `docs/executores-t3-fora-do-t3.md` — desenho de executores tipo T3 fora do T3: OpenCode/DeepSeek na fila difícil, OpenRouter opcional.
- `provas/referencias-coletivas/` — prova isolada de entrada coletiva de referências, sem IA, rede ou token.
- `provas/teste-enciclopedia/` — teste determinístico em PDF real de prova: referências, DOI, ocorrências de citação e órfãs, sem subir o PDF original.
- `clones/` — equivalentes próprios testados: busca local, manutenção wiki, animação própria, catálogo MCP, fichas e `clones/visuais-more/` (hover/toque, fundo canvas, gráficos acessíveis, navbar, CTA e landing próprios).
- `previews/` — prévias HTML da cena, da interface e da fila do Zotero.

## Estado

Fase 1 real em `app.html`, local no navegador, além do protótipo e dos documentos. Aceite com toque real no aparelho ainda pendente. Agente, Zotero, CAPES e API de IA não estão conectados; pontes externas abrem em nova aba sem login automatizado. Nenhum dado real, segredo ou credencial neste repositório.

## Regras que não mudam

- Cada artigo mora uma vez só; trabalhos apontam para ele.
- Figura e tabela guardam recorte, número, legenda, página e trecho que as chama.
- Auditoria separa fidelidade da citação e sustentação no conjunto.
- Quem valida no PDF original é a pesquisadora. IA aponta e justifica; não valida sozinha.
