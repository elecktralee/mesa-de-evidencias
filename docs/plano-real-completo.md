# Mesa de Evidências — plano real completo para sair do protótipo

**Data:** 21/12/2026  
**Estado deste documento:** desenho para decisão da Érica. Nada aqui foi implementado por este plano, nenhum repositório foi alterado por ele e nenhuma integração foi ligada.  
**Base:** repositório público `elecktralee/mesa-de-evidencias`, especificação de uma página de 20/12/2026, clones próprios de 21/12/2026 e correções da Érica em 21/12/2026.  
**Frase de trabalho:** trabalho com fontes → entrada conferida → busca local primeiro → IA só no julgamento → Érica valida no PDF.

## 1. Decisão central

A Mesa real não começa como plataforma com conta, servidor e IA embutida. Ela começa como aplicativo **local-first**, instalável no celular e no computador, publicado como página estática no GitHub Pages, trabalhando sobre arquivos que continuam sendo da Érica.

Isso resolve quatro problemas ao mesmo tempo:

1. **Celular de verdade:** ela importa, busca, anota, aprova fila e prepara auditoria no aparelho, com toque real e sem depender de script no PC.
2. **Token guardado para o julgamento:** inventário, deduplicação, localização, lint, contagem, correspondência página/figura/tabela e busca são determinísticos e locais. IA entra depois, sobre trechos já localizados.
3. **Sem aprisionamento:** o dado canônico continua em pasta portátil com Markdown, PDF, figuras, tabelas, índice, highlights, decisões e exportações. Se a interface sumir, o trabalho continua legível.
4. **Sem custo escondido:** GitHub Pages hospeda só a interface. Artigo, texto em construção e decisão não precisam morar num servidor da Mesa.

A Mesa não substitui a Escrivaninha nem o Zotero. A Escrivaninha continua porta humana de conversão. O Zotero continua referência oficial. A Mesa integra os passos depois da conversão e antes, durante e depois da escrita.

## 2. Ponto de partida corrigido

A explicação antiga começava pelo meio, como se a Mesa só servisse depois que ela convertesse PDFs manualmente. O ponto de partida real é **um trabalho com fontes**. Esse trabalho entra por três portas, e as três usam a mesma biblioteca.

### 2.1 Texto que já existe para verificar

Exemplos: artigo que o Prof. Aparecido mandou, texto dela, tese de alguém próximo, manuscrito que ela vai revisar, capítulo pronto com citações.

Entrada mínima: texto em construção ou texto a revisar, mais fontes citadas quando existirem. A Mesa extrai afirmações e citações, procura cada uma nas fontes importadas e devolve consta, consta diferente, não consta, fonte ausente ou número divergente. Só depois a IA julga fidelidade e sustentação.

### 2.2 Tema ainda sem texto completo

Exemplos: dissertação, capítulo em construção, pergunta de pesquisa, revisão em andamento.

Entrada mínima: tema, pergunta, critérios de inclusão e artigos candidatos. A Mesa organiza biblioteca, extrai evidências localizadas, mostra convergência, contraponto e lacuna no conjunto enviado, e ajuda a escrever depois. Ela não inventa conclusão antes da leitura.

### 2.3 Biblioteca que vai crescer

Exemplos: artigos soltos por área, referências para depois, material de journal club.

Entrada mínima: PDF, Markdown, DOI, título ou link. A Mesa identifica, deduplica, propõe área e trabalho, cadastra no Zotero em fila quando autorizado e arquiva uma vez só.

Regra canônica: **cada artigo mora uma vez só**. Área, tema, método e trabalho são vistas e etiquetas sobre o mesmo registro. O mesmo artigo pode aparecer na dissertação e num texto do Prof. Aparecido sem duplicar arquivo.

## 3. Princípios que mandam no desenho

1. **Quanto menos IA no processo, mais economia de token para quando houver IA no processo.** Busca, inventário, deduplicação, lint, localização e contagem são locais e determinísticos.
2. **Busca local antes de IA.** Se a busca prévia não localizou, a IA recebe “não localizado na busca prévia” e não pode inventar apoio.
3. **Trecho sem endereço não é evidência.** Toda evidência precisa artigo, página, seção, parágrafo ou coordenada equivalente, e caminho para conferir no PDF.
4. **Érica valida.** IA aponta, justifica e marca incerteza. Decisão final, motivo e estado são dela.
5. **Nada some em silêncio.** Importação, mescla, exclusão, correção de metadado e sincronização mostram contagem, antes/depois e caminho de volta.
6. **Arquivo dela, formato aberto.** Markdown, JSON legível, CSV, BibTeX, RIS e ZIP. Banco interno é índice de trabalho, não cofre único.
7. **Celular primeiro.** Se não funciona com toque real no aparelho dela, não está pronto, mesmo que funcione em emulação.
8. **Offline é modo de trabalho, não enfeite.** Pacote sincronizado antes de sair; leitura, anotação, aprovação, escrita e preparação de auditoria sem internet.
9. **Sem API embutida obrigatória.** Assinatura de chat não vira API da página. Pacote para IA escolhida por ela, com aviso de privacidade.
10. **Clone de função, não cópia de ferramenta.** Serviço pago vira equivalente próprio. Componente aberto só entra auditado, com licença, peso e prova isolada.

## 4. Arquitetura local-first em Pages/PWA

### 4.1 Camadas

```text
GitHub Pages
  interface estática da Mesa (HTML/CSS/JS ou framework leve)
  service worker para cache offline da interface
  manifesto PWA para instalar no celular

Aparelho da Érica
  IndexedDB: índice de trabalho, decisões, fila, estado de tela
  Cache Storage: interface e pacote offline escolhido
  File System Access quando disponível: pasta real no computador
  seletor de arquivos/ZIP no celular: importação e exportação

Pasta canônica da Mesa
  Markdown, PDF, figuras, tabelas, índice, highlights, decisões, log
  pode morar no PC, Drive sincronizado, HD externo ou pacote N.O.M.A.D.

Serviços externos opcionais, só com decisão dela
  Zotero: referência oficial e fila de cadastro
  Crossref/OpenAlex/PubMed: metadado e deduplicação
  IA escolhida: julgamento sobre pacote preparado
  agente de bastidor: procura, baixa e registra a origem, converte e deixa na entrada
```

### 4.2 Por que Pages/PWA primeiro

- Publica a interface sem servidor próprio e sem custo mensal obrigatório.
- Instala no celular como aplicativo, com ícone e tela cheia.
- Funciona offline depois da primeira carga, para interface e pacote sincronizado.
- Não recebe artigo nem decisão por padrão. O processamento é no aparelho.
- Atualização é versionada no repositório público, com histórico e volta atrás.

Limites honestos:

- Pages não guarda dado dela nem roda agente. Isso é vantagem de privacidade e limite de automação.
- Navegador de celular pode limitar pasta inteira, tamanho de arquivo e armazenamento persistente. Por isso ZIP e seleção múltipla são caminhos oficiais, não contorno vergonhoso.
- Sincronização automática entre aparelhos não nasce pronta. Primeiro exportação/importação de pacote com registro de conflito. Depois, se ela quiser, Drive ou outro cofre escolhido.

### 4.3 Tecnologia recomendada

Manter simples e auditável:

- Interface web estática, sem backend obrigatório.
- JavaScript/TypeScript leve, com módulos separados por função: entrada, biblioteca, busca, auditoria, Zotero, offline, exportação.
- IndexedDB para estado local e índice de busca.
- Web Worker para inventário, hash, indexação e lint, sem travar a tela do celular.
- Service worker com cache versionado da interface e aviso claro de atualização.
- Testes automatizados de busca, importação, lint, exportação e correspondência.
- Sem biblioteca externa pesada sem auditoria de licença, tamanho e necessidade.

O protótipo atual serve como mapa visual e de fluxo. A versão real reaproveita desenho e decisões, mas troca dado de exemplo por importaç��o, persistência e prova com arquivos reais descartáveis primeiro.

## 5. Arquivos canônicos

A pasta da Mesa é a fonte de verdade portátil. IndexedDB acelera e guarda estado de aparelho, mas exportação completa reconstrói o trabalho.

```text
mesa/
  README.md
  mesa.json
  indice_referencias.md
  highlights_evidencias.md
  decisoes.md
  log.md
  entrada/
  biblioteca/
    <artigo-id>/
      artigo.pdf
      artigo.md
      metadados.json
      figuras/
        figura-01-pagina-04.png
        figura-01.json
      tabelas/
        tabela-01-pagina-06.png
        tabela-01.md
        tabela-01.csv
        tabela-01.json
      auditoria.md
  trabalhos/
    <trabalho-id>/
      trabalho.json
      texto-em-construcao.md
      afirmacoes.json
      highlights.md
      pacote-ia/
        instrucao-auditoria.md
        manifesto.json
  fila/
    zotero.json
    agente.json
  exportacoes/
```

### 5.1 `mesa.json`

Guarda versão do formato, nome da coleção, data de criação, áreas, trabalhos, preferências de busca, sinônimos cadastrados por ela e versão do motor de conversão esperado. Não guarda senha, token, cookie nem chave.

### 5.2 `indice_referencias.md`

Leitura humana e exportável. Por artigo: referência, DOI, chave Zotero, estado, cobertura de leitura, áreas, trabalhos ligados, PDF, Markdown, figuras, tabelas, proveniência e alertas de correção/retratação.

### 5.3 `highlights_evidencias.md`

Por afirmação: texto do trabalho, artigo citado, trecho literal, página, seção, parágrafo, figura/tabela quando houver, o que o estudo fez e encontrou, por que importa, contraponto, estado da busca local, estado da auditoria e decisão da Érica.

### 5.4 `decisoes.md` e `log.md`

`decisoes.md` guarda decisão dela com data, motivo e escopo, para IA não reabrir escolha fechada. `log.md` é registro append-only de importação, aprovação, exportação, sincronização e erro, com contagens.

### 5.5 Identidade de artigo

`artigo-id` estável, gerado uma vez e nunca reutilizado. DOI é identificador bibliográfico importante, mas não único caminho, porque há texto sem DOI, preprint, capítulo e documento interno. Deduplicação usa DOI normalizado, título normalizado, autores, ano e hash do PDF/Markdown.

## 6. Modelo de dados

### 6.1 Entidades principais

| Entidade | Campos mínimos | Regra |
|---|---|---|
| Artigo | id, título, autores, ano, veículo, DOI, chave Zotero, estado, cobertura, áreas, trabalhos, proveniência, hash | mora uma vez só |
| Arquivo | id, artigo_id, tipo, nome, caminho relativo, tamanho, hash, versão, origem | nunca apagar sem confirmação |
| Bloco | id, artigo_id, página PDF, página impressa, seção, parágrafo, ordem, caixa, texto | endereço de cada trecho |
| Figura | id, artigo_id, número, legenda, página, caixa, arquivo, trecho que chama, estado leitura | legenda não substitui gráfico |
| Tabela | id, artigo_id, número, título, página, caixa, recorte, Markdown, CSV, estado conferência | recorte original sempre |
| Trabalho | id, nome, tipo, pergunta, texto, áreas, estado | texto verificar, tema ou biblioteca |
| Afirmação | id, trabalho_id, frase, posição no texto, citações, estado busca, estado auditoria, decisão | sem fonte localizada não vira apoio |
| Evidência | id, afirmação_id, artigo_id, bloco_id, trecho literal, página, motivo, contraponto | fato, interpretação e sugestão separados |
| Decisão | id, alvo, escolha, motivo, data, autora | IA não sobrescreve |
| Fila Zotero | id, candidato, metadado, duplicata provável, alerta, estado aprovação | lote com freio dela |
| Pacote IA | id, trabalho_id, manifesto, arquivos, instrução, provedor escolhido, retorno | envio explícito |
| Conflito sync | id, arquivo, versões, hashes, decisão necessária | nunca mesclar em silêncio |

### 6.2 Estados

Artigo: `candidato`, `entrada`, `duplicado provável`, `aprovado`, `convertido`, `figuras ligadas`, `auditado`, `conferido por Érica`, `arquivado`.

Cobertura: `não lido`, `só resumo`, `parcial`, `integral`, `integral conferido no PDF`.

Busca local: `consta literal`, `consta com outras palavras`, `número divergente`, `não consta no conjunto`, `fonte ausente`, `conferir correspondência`.

Fidelidade: `sustenta`, `sustenta parcialmente`, `contradiz`, `não localizado`, `não testou isso`, `aguardando Érica`.

Sustentação no conjunto: `bem sustentada no conjunto`, `evidência mista`, `achado isolado`, `preliminar ou indireta`, `extrapolação`, `insuficiente`, `aguardando Érica`.

## 7. Importação: pasta, ZIP e celular

### 7.1 Regra de ouro

Importar primeiro inventaria. Nada é movido, renomeado, mesclado ou apagado antes de ela ver contagens e proposta.

Inventário mostra:

- total de arquivos por tipo: Markdown, PDF, imagem, CSV, JSON, outros;
- artigos reconhecidos por DOI, título ou nome;
- duplicatas prováveis;
- arquivos órfãos, sem artigo correspondente;
- figuras sem legenda ou página;
- Markdown sem marcador de página;
- tamanho total e espaço estimado no aparelho;
- proposta de destino por área e trabalho;
- erros por arquivo, sem travar os demais.

### 7.2 Computador

Quando o navegador permitir acesso a pasta, ela escolhe a pasta da Mesa ou pasta de entrada. A Mesa lê subpastas, propõe organização e só grava depois de confirmação. Permissão de pasta é pedida no gesto dela e pode ser revogada pelo navegador.

### 7.3 Celular

Caminhos oficiais:

1. selecionar vários arquivos;
2. importar ZIP da pasta;
3. abrir arquivo compartilhado de outro aplicativo quando o sistema permitir;
4. importar pacote offline sincronizado antes de sair.

Exportação no celular gera ZIP ou arquivos separados para baixar/compartilhar. A tela diz tamanho, contagem e destino antes de gerar.

### 7.4 Drive e pasta sincronizada

Drive entra como pasta sincronizada ou pacote exportado, não como dependência escondida. Se houver integração futura, ela pede autorização explícita, escopo mínimo e mostra o que será lido ou gravado. Nada de cookie de sessão.

## 8. Motor de conversão

Um motor canônico, duas portas:

- **Escrivaninha:** porta humana, original e Markdown lado a lado.
- **Agente/script:** porta automática, chamando o mesmo motor sem clicar na página.

Saída mínima do motor:

- Markdown integral por artigo, sem misturar fontes;
- marcadores de página do PDF e página impressa quando detectável;
- seções, parágrafos e ordem de leitura;
- blocos com caixa delimitadora quando o conversor fornecer;
- figuras separadas com número, legenda, página e recorte;
- tabelas em Markdown, CSV quando extraível e recorte original;
- fórmulas em LaTeX quando possível, com recorte para conferência;
- metadados de conversão: motor, versão, data, hash do PDF, avisos e páginas problemáticas.

Docling é candidato forte a piloto de motor, com licença do código e dos modelos conferida e versão fixada. GROBID é complemento possível para referências, contextos de citação e coordenadas. Nenhum dos dois entra por promessa de post. Piloto usa PDF descartável, compara com Escrivaninha e mede página, figura, tabela, fórmula, OCR e tempo.

PDFMarkdown fica como clone de função e descarte da ferramenta, decisão dela: aproveitar lado a lado, figura ligada, tabela preservada, conversão local e “pergunte a qualquer IA”, fazendo melhor na Escrivaninha.

## 9. Endereço de página, figura e tabela

Cada bloco, figura e tabela nasce com endereço conferível:

```json
{
  "artigo_id": "art_...",
  "pagina_pdf": 7,
  "pagina_impressa": "412",
  "secao": "Resultados",
  "paragrafo": 3,
  "ordem_leitura": 42,
  "caixa": {"x": 0.08, "y": 0.22, "largura": 0.84, "altura": 0.18},
  "hash_texto": "..."
}
```

Coordenadas relativas à página, para funcionar em telas diferentes. Quando o conversor não fornecer caixa, a Mesa guarda página, seção, parágrafo e marca `coordenada ausente`, sem inventar posição.

Conferências automáticas:

- figura citada no texto existe como arquivo;
- figura extraída tem legenda, página e trecho que chama;
- legenda está na página esperada ou vizinha explicada;
- tabela tem título, recorte, linhas/colunas quando extraídas e estado de conferência;
- bloco sem página vira alerta;
- página do PDF sem texto nem imagem explicada vira alerta;
- trecho citado pela IA existe literalmente no Markdown e na página indicada;
- número citado aparece com mesmo valor, unidade, amostra e população, ou divergência é marcada.

Quando não bate, estado é `conferir correspondência`, com PDF, recorte e Markdown lado a lado. Correção manual dela fica registrada e não é sobrescrita pela próxima conversão sem aviso.

## 10. Busca determinística tipo Aquitador

A busca local é o coração econômico da Mesa. Ela roda no aparelho, sem IA, sem internet e sem token.

### 10.1 Índice

Índice invertido dos Markdown e metadados, guardado em IndexedDB e reconstruível a partir da pasta canônica. Normalização: minúsculas, remoção de acento para busca, preservação do trecho original para exibição, radicalização leve em português e inglês quando segura, números com vírgula/ponto, DOI, autor, ano e termo técnico.

Sinônimos são cadastrados por ela, por área. Exemplo: cibercondria, cyberchondria, ansiedade de saúde, health anxiety. Sinônimo sugerido por IA só entra depois de aprovação dela.

### 10.2 Tipos de busca

- frase exata;
- palavras próximas;
- palavra solta;
- número, percentual, valor de p, tamanho de amostra;
- DOI, autor, ano, título;
- figura/tabela por número, legenda ou termo;
- afirmação inteira do texto em construção;
- busca negativa: onde não consta no conjunto importado.

### 10.3 Resultado

Cada resultado devolve artigo, página, seção, parágrafo, trecho literal com destaque, figura/tabela ligada quando houver, cobertura do artigo e botão para abrir PDF na página. Resultado sem página é marcado como localização incompleta.

Para afirmação, a Mesa devolve veredito de busca, não veredito científico:

- consta literalmente;
- consta com outras palavras, com trechos candidatos;
- consta número parecido, mas valor/amostra/população diferentes;
- não consta nos artigos enviados;
- fonte citada ausente;
- correspondência precisa conferência.

### 10.4 Economia medida

Medidor mostra, por trabalho: artigos indexados, afirmações verificadas localmente, trechos localizados sem IA, páginas evitadas de releitura, pacote enviado à IA, tokens estimados ou informados pelo provedor quando houver, e decisões dela. Economia não é promessa genérica; é contagem do processo.

## 11. Auditoria em duas camadas

### 11.1 Fidelidade da citação

Pergunta: o artigo sustenta exatamente aquela frase?

Conferir resumo contra métodos, resultados e discussão. Separar o que foi medido, em quem, com qual desenho, qual resultado e qual limite. Estado final só com trecho localizado ou ausência registrada depois de busca local e leitura integral declarada.

### 11.2 Sustentação no conjunto

Pergunta: mesmo fiel, a citação merece entrar?

Comparar desenho, população, amostra, medida, limitações, convergência, divergência e contraponto entre estudos do conjunto. Sem busca ampla registrada, a frase correta é “no conjunto de artigos enviado”, nunca “no campo inteiro”.

Exemplo-guia dela: estudo em células sobre agrião e colágeno pode gerar hipótese; não sustenta afirmar que comer agrião à noite aumenta colágeno em pessoas.

### 11.3 Contraponto obrigatório

Afirmação importante exige busca deliberada de contraponto: estudo nulo, resultado contrário, população diferente, medida fraca, retratação, correção e limitação que muda a interpretação. Ausência de contraponto no conjunto é registrada como ausência no conjunto, não como prova universal.

### 11.4 Separação de vozes

Cada cartão separa:

- **fato da fonte:** trecho literal e localização;
- **interpretação da Érica:** o que ela entende e decide;
- **sugestão da IA:** julgamento, risco e alternativa de redação;
- **desconhecido:** o que não foi localizado, lido ou conferido.

Inferência plausível não vira fato. Confiança e contradição ficam visíveis.

## 12. Zotero com fila de aprovação em lote

Cadastro automatizado com freio dela:

1. Entra DOI, título, link ou PDF.
2. Sistema confere Crossref, OpenAlex e PubMed quando aplicável.
3. Deduplica por DOI e título normalizado contra Mesa e Zotero.
4. Prepara candidato com metadados, tags de área/origem e nota de proveniência.
5. Fila mostra prontos, duplicados prováveis e alertas de metadado divergente.
6. Ela aprova prontos em lote, segura alertas e decide item a item só onde houver dúvida.
7. Item aprovado entra em coleção de entrada do Zotero. Coleção final só depois de decisão dela.
8. Mesa guarda chave Zotero, DOI e estado: candidato, cadastrado, duplicado, aprovado, convertido, auditado.
9. Correção, retratação e metadado divergente viram alerta, não sobrescrita silenciosa.

Credencial do Zotero nunca vai para chat, repositório ou arquivo da Mesa. Integração real usa fluxo seguro de autorização ou chave guardada no cofre apropriado, com escopo mínimo e revogação explicada.

Enquanto a integração não estiver ligada, a Mesa exporta BibTeX/RIS e lista de candidatos para importação manual, sem fingir automação.

## 13. Agente de bastidor

Agente separado faz parte repetitiva, não julgamento científico.

Pode:

- procurar artigo nas fontes combinadas;
- conferir duplicata antes de baixar;
- baixar PDF;
- chamar motor de conversão;
- deixar Markdown, figuras, tabelas e proveniência em `entrada/`;
- preparar fila Zotero;
- entregar relatório consolidado com contagens.

Não pode:

- auditar sustentação;
- escrever conclusão;
- apagar, mesclar ou arquivar sem confirmação;
- usar fonte sem proveniência registrada como fonte científica;
- enviar pacote à IA sem escolha dela;
- pingar achado por achado. Entrega vem consolidada.

Fontes registradas: CAPES/CAFe quando ela estiver logada, SciELO, PubMed, Europe PMC, editora, repositório institucional e PDF aberto. IAs da CAPES são exploração inicial, nunca fonte final nem citação. Artigo encontrado por elas só entra depois de DOI, PDF, conversão integral e conferência.

## 14. IA escolhida e pacote de auditoria

Sem API embutida obrigatória. A Mesa prepara pacote; ela escolhe destino.

Pacote contém manifesto com:

- trabalho e pergunta;
- texto em construção;
- afirmações extraídas;
- resultado da busca local por afirmação;
- trechos localizados com página/seção/parágrafo;
- Markdown integral dos artigos necessários;
- índice de referências;
- figuras/tabelas relevantes, só quando afirmação depender delas;
- decisões já tomadas por ela;
- instrução de auditoria com estados permitidos;
- regra de não inventar apoio onde busca prévia não localizou;
- formato de retorno esperado em Markdown/JSON legível.

Antes de enviar, tela mostra provedor escolhido, arquivos, tamanho estimado, dado pessoal detectado quando houver e aviso de privacidade. Assinatura de chat não é API. API futura só opcional, com chave fora da página, teto de gasto, registro de custo e decisão dela.

Retorno da IA entra como sugestão auditável. A Mesa confere se trecho citado existe, se página bate, se estado é válido e se decisão anterior foi respeitada. Trecho inventado ou página errada vira alerta, não evidência.

Modelo local offline pode julgar caso simples sobre pacote completo, com busca exata, trecho/página obrigatórios e casos dourados. Caso difícil, contradição ou baixa confiança fica marcado para revisão com conexão.

## 15. Offline, N.O.M.A.D. e sincronização

### 15.1 Pacote praia

Antes de sair, ela monta pacote fechado:

- artigos aprovados e Markdown integral;
- figuras e tabelas;
- índice e highlights;
- texto em construç��o;
- fila Zotero e tarefas;
- decisões e log;
- busca local indexada;
- flashcards quando existirem.

A tela mostra tamanho, contagem e o que ficou fora. Offline ela lê, anota, aprova fila, escreve, revisa flashcards, busca localmente e prepara pacote de auditoria.

Busca nova, CAPES, download, cadastro externo e IA em nuvem esperam conexão. Conversão local e modelo local entram só se hardware aguentar sem cozinhar bateria.

### 15.2 Sincronização e conflito

Cada arquivo exportado leva hash, data, aparelho de origem e versão do formato. Ao voltar:

1. Mesa compara hashes e contagens.
2. Arquivo igual não faz nada.
3. Arquivo novo entra como novo.
4. Arquivo alterado nos dois lados vira conflito visível.
5. Decisão dela nunca é sobrescrita por sincronização.
6. Ela escolhe manter, mesclar manualmente ou guardar as duas versões.
7. Log registra escolha e motivo quando ela quiser.

Sincronização automática futura só depois desse comportamento estar provado com pacote manual. Automação que apaga ou mescla sozinha fica fora.

## 16. Privacidade e segurança

- Dado científico dela fica no aparelho e na pasta escolhida por padrão.
- Pages serve interface, não recebe artigo, texto ou decisão.
- Nenhum segredo em repositório, Markdown, JSON da Mesa ou chat.
- Token de Zotero, API ou serviço externo fica em cofre/fluxo seguro, com escopo mínimo.
- Pacote para IA mostra conteúdo antes do envio e registra destino escolhido.
- Documento com dado pessoal passa por detecção/máscara tipo Presidio quando aplicável, com revisão humana antes de envio.
- PDF de participante, prontuário, dado de coleta e material sensível não entram na Mesa de literatura sem decisão específica e separação clara.
- Exportação avisa quando contém PDF integral, texto em construção ou anotação pessoal.
- Backup é ZIP portátil com manifesto e hash. Restaurar mostra contagens antes de gravar.
- Dependência externa nova exige licença, tamanho, manutenção, risco e prova isolada.

## 17. Interface real

Duas vistas sobre os mesmos dados:

- **Cena da mesa:** entrada/mapa com objetos e contagens clicáveis, etiquetas legíveis no celular e caminho direto para função.
- **Vista de trabalho:** biblioteca, busca local, auditoria, fila Zotero, entrada, cuidados, arquivos e offline.

Regras de celular:

- botões grandes e barra de polegar;
- painel de detalhe no máximo metade da tela, com Recolher visível;
- campos sem zoom automático indesejado;
- nenhum texto cortado sem caminho para ler inteiro;
- gesto esperado escrito em cada função nova;
- prova emulada declarada emulada;
- aceite só com toque real no aparelho dela.

Funções por área:

| Área | Função real |
|---|---|
| Entrada | importar pasta/ZIP/arquivos, inventário, duplicatas, proposta |
| Biblioteca | artigos por área/trabalho, cobertura, proveniência, retratação |
| Busca local | Aquitador, consta/não consta, número divergente, fonte ausente |
| Auditoria | fidelidade, sustentação, contraponto, decisão dela |
| Figuras/tabelas | recorte, legenda, página, coordenada, conferência |
| Zotero | fila em lote, alertas, exportação BibTeX/RIS |
| Agente | fila consolidada, estado, erro, onde parou |
| Cuidados | lint, órfãs, links quebrados, highlights órfãos, backup |
| Offline | pacote praia, tamanho, sincronização, conflito |
| Arquivos | exportar Markdown, BibTeX, RIS, ZIP, restaurar backup |

Flashcards, mapa de conceitos e medidor de dreno entram como camadas ligadas à fonte, depois do núcleo provado. Flashcard sem trecho e página não entra. Mapa de lacuna sem busca registrada é hipótese, não lacuna provada.

## 18. Testes e casos dourados

### 18.1 Testes automáticos

- importação de pasta/ZIP com contagens;
- deduplicação por DOI, título e hash;
- busca frase, palavra, número, acento e sinônimo;
- página/seção/parágrafo do resultado;
- figura sem legenda, tabela sem recorte, bloco sem página;
- lint de órfã, link quebrado, duplicata e highlight órfão;
- exportação e restauração com hash;
- pacote IA com manifesto completo;
- retorno IA com trecho inventado sendo recusado;
- conflito de sincronização sem sobrescrever decisão;
- interface mobile sem overflow e painel recolhível.

### 18.2 Casos dourados científicos

Conjunto pequeno, conhecido e revisado por ela:

1. afirmação sustentada literalmente;
2. resumo promete mais que métodos/resultados;
3. estudo em células usado para afirmação humana;
4. número certo com população errada;
5. citação fiel, mas evidência isolada;
6. contraponto forte no conjunto;
7. artigo retratado ou corrigido;
8. figura sustenta, legenda engana;
9. tabela com célula embaralhada na conversão;
10. fonte citada ausente;
11. afirmação sem apoio no conjunto;
12. decisão anterior dela que IA tenta reabrir.

Mudança em busca, auditoria, motor ou modelo local só entra depois de passar nos casos dourados e declarar regressão.

### 18.3 Aceite no aparelho

Cada fase termina com roteiro curto de toque para ela: importar, buscar, abrir PDF na página, aprovar fila, recolher painel, exportar e restaurar em cópia descartável. Emulação ajuda a preparar; aceite é dela.

## 19. Fases com aceite

### Fase 0 — Congelar desenho e formato

Entrega: este plano aprovado, formato de pasta versionado, estados fechados, casos dourados iniciais e lista do que fica fora.

Aceite: Érica aprova ponto de partida, arquivo canônico, busca antes IA e critério de sair do protótipo.

### Fase 1 — Mesa local real mínima

Entrega: PWA em Pages, importação Markdown/TXT/ZIP pelo celular, biblioteca local, busca Aquitador, highlights, decisões salvas, exportação ZIP/Markdown/BibTeX/RIS.

Aceite: três artigos reais convertidos entram sem misturar; busca acha trecho com página; afirmação sem apoio é marcada; exportar e restaurar em cópia descartável funciona; toque dela no celular aprova.

### Fase 2 — PDF, figuras e tabelas endereçadas

Entrega: importação de pacote da Escrivaninha com PDF, Markdown, figuras, tabelas, coordenadas quando houver, conferência lado a lado e alertas de correspondência.

Aceite: figura/tabela abre no recorte e página certos; erro proposital de legenda/página é detectado; tabela complexa guarda recorte original.

### Fase 3 — Auditoria com pacote para IA escolhida

Entrega: extração de afirmações, busca prévia por afirmação, pacote com manifesto, importação do retorno, conferência de trecho/página e decisão dela registrada.

Aceite: casos dourados passam; trecho inventado é recusado; IA não reabre decisão; custo/token estimado aparece antes do envio.

### Fase 4 — Zotero em fila

Entrega: candidatos por DOI/título, deduplicação, fila de aprovação em lote, exportação e integração real somente com autorização e escopo mínimo.

Aceite: lote aprova prontos, alerta segura dúvida, duplicata não entra duas vezes, chave Zotero fica ligada ao artigo.

### Fase 5 — Agente de bastidor e motor separado

Entrega: agente procura, baixa e registra a origem, chama motor, deixa entrada consolidada; motor gera mesmo pacote da Escrivaninha com versão registrada.

Aceite: fila de artigos chega com proveniência, duplicata conferida, erro por item sem travar lote e nenhuma decisão científica automática.

### Fase 6 — Offline praia e sincronização

Entrega: pacote N.O.M.A.D., trabalho offline completo no núcleo, retorno com conflito visível e log.

Aceite: ela trabalha sem internet em cópia real, volta, sincroniza e nenhuma decisão é sobrescrita.

### Fase 7 — Camadas de estudo e mapa

Entrega: flashcards ligados à fonte, mapa de conceitos/lacuna com busca registrada, rubrica de método, glossário e medidor de tempo/token/erro.

Aceite: cada cartão e nó do mapa volta para trecho, página e decisão; lacuna sem busca registrada é chamada hipótese.

## 20. Riscos e mitigação

| Risco | Mitigação |
|---|---|
| Conversão embaralha tabela/f��rmula | recorte original, CSV/Markdown, alerta e conferência lado a lado |
| IA inventa trecho ou página | busca prévia, conferência literal do retorno, recusa de evidência inválida |
| Celular limita pasta/armazenamento | ZIP, seleção múltipla, pacote offline, aviso de tamanho |
| Sincronização sobrescreve decisão | hash, conflito visível, decisão protegida, log |
| Zotero duplica ou sobrescreve metadado | fila, deduplicação, alerta, coleção de entrada |
| Agente baixa fonte errada ou sem proveniência registrada | fonte combinada, proveniência, aprovação dela |
| Custo de API aparece sem controle | sem API obrigatória, pacote manual, teto e registro se API entrar |
| Interface bonita esconde função | cena é mapa, vista de trabalho manda, aceite por toque |
| Corpus pequeno vira veredito de campo | linguagem “no conjunto enviado”, contraponto e busca registrada |
| Dependência externa pesada ou licença ruim | auditoria item a item, prova isolada, equivalente próprio |

## 21. Custos

Custo obrigatório da Fase 1: zero mensal além do que ela já tem, usando Pages para interface e aparelho/pasta dela para dado.

Custos possíveis depois, só com decisão dela:

- armazenamento Zotero acima do gratuito;
- API de IA se ela escolher automação paga;
- hardware N.O.M.A.D. ou armazenamento externo;
- serviço de sincronização se exportação manual ficar pesada;
- tempo de manutenção de motor local pesado, como Docling/GROBID, medido em disco, bateria e atualização.

Regra dela continua: o que for pago, recriar equivalente próprio quando fizer sentido, sem copiar código, texto ou asset protegido.

## 22. O que não fazer

- Não transformar Mesa em rede social, feed infinito ou ranking opaco.
- Não embutir IA obrigatória nem esconder provedor/custo.
- Não chamar resumo de leitura integral.
- Não aceitar evidência sem trecho e localização.
- Não apagar, mesclar ou sincronizar em silêncio.
- Não pedir cookie de sessão.
- Não guardar segredo em repo ou pasta da Mesa.
- Não instalar MCP, skill ou motor pesado em massa por lista de post.
- Não usar IA da CAPES como fonte final.
- Não declarar lacuna de campo a partir de corpus pequeno.
- Não publicar dado real, PDF protegido ou texto dela sem decisão explícita.
- Não trocar decisão fechada dela por sugestão de IA ou agente.

## 23. Critérios para sair do protótipo

A Mesa sai do protótipo quando todos estes itens forem verdadeiros ao mesmo tempo:

1. Importa arquivos reais dela pelo celular e pelo computador, com inventário e contagens que batem.
2. Biblioteca guarda artigo uma vez só, com DOI/Zotero quando houver, proveniência, cobertura e estado.
3. Busca local encontra e não encontra com página, seção, parágrafo e trecho conferível.
4. Figura e tabela abrem recorte, legenda, página e trecho que chama, com alerta quando correspondência falha.
5. Afirmação sem apoio é marcada sem inventar evidência.
6. Pacote para IA escolhida é gerado com manifesto, busca prévia e aviso de privacidade.
7. Retorno de IA com trecho ou página inventados é detectado.
8. Decisão dela fica salva, exportável e protegida de sincronização e de IA.
9. Exportação ZIP/Markdown/BibTeX/RIS restaura em cópia descartável com hash conferido.
10. Modo offline trabalha no núcleo e volta com conflito visível.
11. Casos dourados passam e regressão é declarada.
12. Érica aprova por toque real no aparelho, não só por emulação.

Antes disso, o nome honesto continua protótipo, mesmo que a tela esteja bonita.

## 24. Decisões pendentes da Érica

1. Aprovar este plano como desenho real ou pedir corte de escopo.
2. Escolher primeiro trabalho real de teste: texto do Prof. Aparecido, dissertação, revisão ou biblioteca por área.
3. Escolher três artigos reais descartáveis para aceite da Fase 1.
4. Decidir se Fase 1 já entra no repo público como aplicativo real ou fica em ramo separado até aceite dela.
5. Decidir destino canônico inicial da pasta: PC, Drive sincronizado, ZIP no celular ou pacote N.O.M.A.D.
6. Autorizar ou adiar integração real com Zotero depois da fila exportável funcionar.
7. Escolher IA padrão para pacote de auditoria, sem embutir API.
8. Definir limite de tamanho do pacote praia e o que pode ficar fora offline.

## 25. Próximo passo recomendado

Aprovar ou corrigir este plano. Depois, implementar somente a Fase 1 em ramo separado, com três artigos reais de teste, prova emulada declarada e roteiro de toque para aceite dela. Nada de agente, Zotero real ou API antes do núcleo local provar importação, busca, decisão e exportação no celular.

## 26. Adendo de 21/12: processo inicial sem IA e entrada coletiva de referências

Perguntas da Érica depois da entrega deste plano: se o processo inicial de
busca em lote e conversão dá para fazer sem IA, e se a Mesa localiza o grupo
de referências de um documento como o do QI do Prof. Aparecido, ou recebe só
esse bloco colado no lugar de busca coletiva.

Resposta registrada no desenho: sim para os dois. Busca em lote roda por regra
fixa nas quatro pernas dela, com consulta, data, fonte e critério registrados;
conversão roda no motor local da Escrivaninha; IA entra depois, no julgamento
de fidelidade e sustentação. A entrada coletiva de referências vira uma porta
de entrada da Fase 1: documento inteiro ou bloco colado, seção localizada por
título, entradas separadas, DOI/ano/autor extraídos, duplicata detectada e
fila com estado por item para aprovação em lote dela, antes de qualquer
consulta a Crossref/OpenAlex, download de PDF ou cadastro no Zotero.

Prova isolada rodada em 21/12, sem IA e sem rede, fora da Mesa e do repo:
`workspace/proactivity/mesa-referencias-coletivas-21-12/`. Documento sintético
com corpo, referências e apêndice rendeu seção localizada e 5 entradas com
estados conferidos; bloco numerado colado rendeu 2 entradas. Referência
quebrada sai marcada para revisão dela, sem metadado inventado.

## 27. Adendo de 21/12: integração entre triagem sem IA e julgamento com IA

Perguntas da Érica sobre integração: como seria com IA,
se sem IA dá para se aproximar desse julgamento, quão mais dá para aproximar,
como integrar as duas camadas e se é assim que funciona no NotebookLM.
Este adendo registra o desenho proposto na conversa; aprovação dela ainda
pendente, não é decisão fechada.

Integração por estados, em sete etapas:

1. Entrada sem IA: documento, bloco de referências ou DOI; referências,
   ocorrências no corpo, página, seção, parágrafo, frase e fonte ligada;
   órfãs dos dois lados aparecem aqui.
2. Fonte sem IA: artigo localizado por DOI ou metadado, PDF
   convertido pelo motor, Markdown integral com página, figura, tabela e
   legenda endereçados.
3. Confronto sem IA: busca local por palavra, sinônimo cadastrado, número,
   unidade, população, método, resultado e negação; semelhança matemática
   local ordena candidatos com limiar visível. Estados transparentes: consta,
   consta com outras palavras, consta diferente, não localizado ou risco de
   extrapolação. Sinais formais de risco incluem número ou amostra trocados,
   negação, verbo forte demais para estudo preliminar e célula usada como
   pessoa. Pontuação é triagem, nunca veredito científico.
4. Fila para IA: só sobe caso duvidoso, contraditório, central para o texto
   ou de baixa correspondência. Pacote pequeno: frase dela, ocorrência,
   trechos candidatos com página, método da fonte, estado da busca local e
   pergunta exata de julgamento.
5. Julgamento com IA: fidelidade e sustentação no conjunto, sempre com
   trecho literal e página; não localizado não vira apoio inventado;
   contradição nomeia os dois lados.
6. Decisão dela: confere no PDF, aceita, corrige ou rejeita; decisão
   registrada vira caso dourado para testar a busca local seguinte.
7. Economia visível: ocorrências resolvidas sem IA, quantas subiram, tokens
   gastos e evitados. Nenhuma porcentagem de economia prometida antes de
   testar com artigos reais convertidos.

Limite da aproximação sem IA: nuance de limitação na discussão, força real
do desenho para a afirmação específica, contradição sutil entre populações
parecidas e frase fiel ao artigo mas fraca no campo continuam pedindo IA
ou leitura dela.

NotebookLM, conferido na ajuda oficial do Google em 21/12/2026
(https://support.google.com/gemininotebook/answer/16179559?hl=pt-BR):
o modelo usa as fontes enviadas para responder e usa trechos, textos e
imagens das fontes como citações verificáveis. Semelhança com a Mesa:
recuperar trecho da fonte antes de gerar. Diferença de desenho: a ajuda
oficial descreve conversa ancorada em fontes com o modelo no centro; a Mesa
propõe auditoria determinística primeiro (referência, ocorrência, órfã,
confronto formal), IA chamada só na fila difícil, livro-razão de afirmações,
Zotero, decisão dela registrada e exportação portátil. Ausência de um recurso
na página de ajuda não prova que ele não exista no produto.


## 28. Adendo de 23/12: módulo Perfil bibliométrico

Érica aprovou em 23/12/2026 adicionar ao plano da Mesa um módulo **Perfil
bibliométrico**, inspirado na função do Publish or Perish. A Mesa recria a
função com código, texto e interface próprios, sem copiar código, interface,
assets ou textos do Publish or Perish. Este adendo registra desenho aprovado;
ele não declara o módulo implementado.

### 28.1 Para que serve

O módulo prova, com fonte e data, a parte bibliométrica da descoberta e do
core por artigo. Ele responde quanto um trabalho foi citado, em que ritmo,
por quem, em quais periódicos e anos, e quais trabalhos posteriores citam,
corrigem, replicam ou contestam esse trabalho. Número bibliométrico ajuda a
ordenar e a procurar; ele não prova qualidade, fidelidade de citação nem
sustentação de afirmação. Quem sustenta é o trecho localizado na fonte, com
página, seção e decisão da Érica.

### 28.2 Consulta salva e reproduzível

Cada consulta fica salva como objeto próprio da Mesa, ligada ao trabalho,
tema ou artigo que a motivou. Tipos de consulta: tema, autor, periódico e
artigo. A ficha da consulta guarda:

- texto exato da consulta e filtros usados;
- tipo de consulta e objeto ligado;
- fonte consultada, data e hora da consulta e janela temporal;
- limite de resultados, ordenação pedida e total devolvido pela fonte;
- arquivo bruto ou resposta normalizada guardada quando a fonte permitir;
- estado da coleta: completa, parcial, bloqueada, importada ou aguardando
  conferência;
- quem aprovou incluir candidatos na biblioteca ou na fila do Zotero.

Repetir a consulta cria nova coleta datada, sem apagar a anterior. Diferença
entre coletas aparece como mudança de contagem, entrada nova, saída,
duplicata resolvida ou metadado corrigido.

### 28.3 Fontes do núcleo e importações

Fontes do núcleo, por API ou metadado estruturado: OpenAlex, Crossref,
Semantic Scholar e PubMed. Cada resultado guarda a fonte de cada campo,
porque contagem de citações, ano, periódico e autores podem divergir entre
bases.

Scopus e Web of Science entram por importação de exportação feita pela Érica
no acesso dela, em CSV, BibTeX, RIS ou formato equivalente que a Mesa saiba
ler. A Mesa não automatiza login nessas bases nem guarda senha, cookie ou
sessão. Importação guarda arquivo de origem, data, base, consulta declarada
e contagem de linhas lidas, aceitas, duplicadas e rejeitadas.

Google Scholar fica fora do núcleo. Contagem dele mistura duplicata, versão,
documento sem revisão e registro difícil de reproduzir; se um dia entrar,
entra como fonte secundária nomeada, nunca como contagem canônica escondida.

### 28.4 Deduplicação de variantes

Antes de qualquer métrica, resultados passam por deduplicação determinística:

1. DOI normalizado igual junta registros, preservando divergências de campo.
2. Sem DOI, título normalizado, ano e primeiro autor formam chave candidata.
3. Preprint, versão aceita e versão publicada ficam ligados como versões do
   mesmo trabalho, sem somar citações duas vezes sem declarar a regra.
4. Título parecido com ano, autor ou periódico divergente vai para revisão
   dela, com os dois registros lado a lado.
5. Registro sem DOI continua visível com estado próprio; ausência de DOI não
   vira ausência de existência.

A tela de duplicatas mostra o que será juntado, o que fica separado e qual
campo vence em cada divergência. Nada é apagado em silêncio: variante juntada
continua rastreável na ficha do trabalho canônico.

### 28.5 Métricas e distribuições

Para cada trabalho, autor, periódico ou conjunto da consulta, o módulo pode
mostrar:

- citações totais por fonte, com data da coleta;
- citações por ano e idade do trabalho;
- velocidade recente de citação, com janela declarada;
- distribuição dos trabalhos citantes por ano, autor e periódico;
- distribuição dos trabalhos do conjunto por ano, autor e periódico;
- trabalhos que citam o artigo, o chamado cited-by, com ligação para a ficha
  de cada citante;
- autocitação quando a fonte permitir identificar, marcada como dado, sem
  punição automática;
- correção, retratação, réplica e comentário ligados ao trabalho quando a
  fonte trouxer esse vínculo.

h-index e índices parecidos podem aparecer só como dado bibliométrico
secundário de autor ou conjunto, sempre com fonte, data e tamanho do
conjunto. h-index não é prova de qualidade, não entra como critério de
aceitação de artigo e não substitui leitura do texto. A regra continua ler o
texto, não a reputação do autor.

Não há ranking único misturando citação, impacto, idade, relevância e
qualidade numa nota só. Cada número aparece com nome, fonte, data, janela e
denominador quando houver. Ordenar por uma coluna é escolha visível dela,
não veredito da Mesa.

### 28.6 Ligação com as quatro pernas e o contraponto

O módulo alimenta as quatro pernas da descoberta sem trocar a ordem nem a
prova de cada uma:

1. **Mais citados:** contagem total e por ano, com fonte, data e janela.
   Artigo antigo com muitas citações e artigo recente com velocidade alta
   aparecem como sinais diferentes.
2. **Seminais:** idade, persistência e velocidade de citação entram como
   sinal de procura. Seminal confirmado exige prova escrita de origem de
   conceito, método, medida ou virada; bibliometria sozinha não confirma.
3. **Fator de impacto como peso:** valor, ano, fonte e data ficam em campo
   próprio do periódico, separados das citações do artigo. Impacto pesa como
   desempate e alerta; não resgata método fraco nem barra seminal, literatura
   brasileira ou latino-americana.
4. **Mais novos:** recência, relevância para a pergunta e velocidade inicial,
   sem punir trabalho novo por ainda ter pouca citação acumulada.

Contraponto atravessa as quatro pernas pelo cited-by: trabalhos citantes são
filtrados e lidos em busca de crítica, réplica, correção, retratação,
resultado contrário e resposta posterior. Filtro por palavra no título ou
resumo só monta fila; contraponto confirmado exige trecho localizado e
decisão dela.

### 28.7 Exportação e Zotero

Resultado conferido exporta em CSV para planilha, BibTeX e RIS para Zotero e
outros gerenciadores, e Markdown ou JSON para o pacote da Mesa. Exportação
guarda consulta, fonte, data, janela, regra de deduplicação e estado de cada
item. Candidato só entra na coleção final do Zotero pela fila de aprovação em
lote dela; exportar não é aprovar.

### 28.8 Aceite do módulo

O módulo só conta como pronto quando, numa consulta real dela:

1. consulta salva repete com nova coleta datada e diferença visível;
2. contagens por fonte batem com o total lido, aceito, duplicado e rejeitado;
3. variante duplicada junta sem apagar rastreabilidade;
4. mais citados, seminal, impacto, mais novos e contraponto aparecem
   separados, cada um com sua prova;
5. cited-by abre a ficha do trabalho citante;
6. CSV, BibTeX e RIS importam sem perder DOI, ano, autores e periódico;
7. Érica confere no celular, com toque real, e aprova ou pede correção.
