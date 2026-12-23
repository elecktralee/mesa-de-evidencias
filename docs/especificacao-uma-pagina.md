# Mesa de Evidências — especificação de uma página

**Para quem:** Érica, consumo próprio.  
**Objetivo:** integrar os passos depois da conversão, sem transformar a Escrivaninha em outra coisa. A Escrivaninha continua sendo a ferramenta de conversão de texto; esta interface recebe o Markdown e as figuras dela e organiza referência, evidência, auditoria e mapa.  
**Frase da tela:** “Importe os Markdown → escreva → confira as fontes → valide no PDF.”

## Fluxo único

1. Érica converte os PDFs na Escrivaninha e escolhe a pasta do projeto no computador ou no Drive.
2. A Mesa importa um Markdown integral por artigo, sem misturar fontes, junto das figuras separadas com número, legenda e página.
3. A Mesa confirma DOI e referência. Quando houver item no Zotero, o registro guarda DOI e chave do Zotero para evitar duplicata e citação desencontrada.
4. Érica escolhe o texto em construção e clica em **Preparar auditoria**.
5. A Mesa monta um pacote para a IA que ela escolher: texto em construção, Markdown integral dos artigos, índice, figuras relevantes e instrução de auditoria. Nenhuma IA é chamada automaticamente pela página.
6. A IA lê primeiro o texto em construção, identifica afirmações e citações, depois lê integralmente cada artigo. Ela devolve os arquivos de auditoria para a mesma pasta.
7. Érica abre cada evidência no PDF original e decide. A IA aponta e justifica; quem valida é ela.

## Arquivos salvos na pasta escolhida

```text
projeto/
  texto-em-construcao.md
  indice_referencias.md
  highlights_evidencias.md
  artigos/
    autor-ano-titulo-curto/
      artigo.pdf
      artigo.md
      figuras/
        figura-01-pagina-04.png
      auditoria.md
  pacote-ia/
    instrucao-auditoria.md
```

`indice_referencias.md` guarda, por artigo: referência, DOI, chave Zotero quando houver, PDF, Markdown, figuras, estado de leitura e uso previsto no texto.

`highlights_evidencias.md` guarda, por afirmação: frase do texto em construção; artigo citado; trecho literal; página, seção e parágrafo; o que o estudo realmente fez e encontrou; por que aquela evidência importa; e estado da conferência.

## Duas auditorias, sem misturar

**1. Fidelidade da citação.** O artigo sustenta exatamente aquela frase? Conferir resumo contra métodos, resultados e discussão. Estados: `sustenta`, `sustenta parcialmente`, `contradiz`, `não localizado`, `não testou isso`.

**2. Sustentação no conjunto e no campo.** Mesmo fiel, a citação merece entrar? Comparar desenho, população, medida, amostra, limitações, convergência e contraponto entre os estudos. Estados: `bem sustentada no conjunto`, `evidência mista`, `achado isolado`, `preliminar ou indireta`, `extrapolação`, `insuficiente`. Sem busca ampla, a conclusão deve dizer “no conjunto de artigos enviado”, nunca “no campo inteiro”.

Exemplo de regra: estudo em células sobre agrião e colágeno pode gerar hipótese; não sustenta afirmar que comer agrião à noite aumenta colágeno em pessoas.

## Tela

Uma interface separada da Escrivaninha, para os passos seguintes. No topo: nome do projeto, pasta do projeto, texto em construção e área para importar os Markdown e figuras vindos da Escrivaninha. Abaixo: lista dos artigos com referência/DOI e estado de cada um: `aguardando Markdown`, `Markdown importado`, `figuras ligadas`, `auditoria preparada`, `conferido por Érica`. Botões principais: **Importar Markdown**, **Preparar auditoria**, **Abrir índice**, **Abrir highlights**. Erro em um artigo não trava os outros; a tela diz qual registro falhou e por quê.

## IA, privacidade e tokens

Conversão e organização acontecem localmente. Enviar o pacote ao Claude, Antigravity, DeepSeek, Manus ou outra IA é escolha explícita de Érica, com aviso de que o conteúdo vai para aquele provedor. Assinatura de chat não vira API da página. Markdown integral não garante economia de token na primeira leitura; a economia vem depois, quando índice e highlights evitam reler todos os artigos a cada escrita. Figura só entra no pacote quando uma afirmação depender dela.

## Aceite mínimo

Com três artigos reais convertidos na Escrivaninha, a Mesa deve: importar os três sem misturar; preservar página e legenda das figuras; gerar índice e pacote completos; permitir localizar no PDF cada trecho citado; marcar uma afirmação não sustentada sem inventar apoio; e deixar claro o que foi lido integralmente, o que ficou pendente e o que Érica ainda precisa validar.

**Fora da primeira versão:** API embutida, conta de usuário, síntese automática do campo inteiro, substituição do Zotero e qualquer veredito sem trecho e localização.

## Organização das pastas

Markdown baixado da Escrivaninha entra em `entrada/`. A Mesa reconhece DOI ou título, confere duplicata e propõe destino antes de arquivar. Trabalho pequeno pode guardar tudo em `trabalhos/<trabalho>/`. Coleção grande usa prateleiras por área em `biblioteca/<area>/`. Regra canônica: cada artigo e seu Markdown moram uma vez só; trabalhos diferentes apontam para ele por índice e highlights, sem copiar arquivo. A interface oferece vista por área e vista por trabalho sobre a mesma coleção.

## Automação de bastidor

Um agente separado pode procurar artigos nas fontes combinadas, baixar PDF, enviar para a Escrivaninha converter e deixar Markdown e figuras em `entrada/`, com origem, DOI e estado registrados. Ele confere duplicata antes de baixar, não audita, não escreve e não decide sustentação. Conversão por ferramenta local não precisa gastar token de IA. Entrega da fila vem consolidada.

## Importar pasta

A Mesa deve aceitar importar uma pasta inteira do computador, lendo subpastas, Markdown, PDFs e imagens. Ela primeiro inventaria e mostra contagens, reconhece DOI/título, aponta duplicatas e propõe organização por área ou trabalho. Nada é movido ou apagado na importação sem confirmação. No Drive, a escolha é pela pasta compartilhada ou sincronizada. No celular, quando o navegador não permitir pasta, as alternativas são selecionar vários arquivos ou importar um ZIP da pasta.

## Acréscimos prudentes, a partir das skills e referências vistas

Prioridade alta: registro de cobertura por artigo (lido integralmente, parcial, só resumo ou pendente); proveniência com origem, DOI, versão e hash do arquivo; checagem de correção/retratação; busca deliberada de contraponto; estado de confiança e contradição sem endurecer inferência como fato; lint de duplicatas, links quebrados, highlights órfãos e afirmações sem fonte; log de decisões de Érica; backup e exportação em Markdown, BibTeX/RIS e ZIP.

Prioridade média: rubrica curta de método e aplicabilidade; auditoria específica de figuras e tabelas; glossário de termos e medidas; registro de busca do jornal com critérios e data; medidor de tempo, tokens e erros corrigidos; casos dourados para testar mudanças na auditoria antes de confiar nelas.

Não acrescentar agora: feed infinito, ranking opaco de relevância, IA embutida obrigatória, grafo bonito sem função, automação que apaga ou mescla sozinha, nem veredito de campo a partir de corpus pequeno.

## Motor de conversão e interfaces

A Escrivaninha é a interface humana do conversor. O agente de bastidor não precisa clicar nela: ele chama o mesmo motor de conversão por script, biblioteca ou comando, quando esse motor estiver separado da página. Arquitetura prudente: um motor canônico, duas portas — Escrivaninha para Érica converter manualmente e agente para converter em fila — gerando o mesmo Markdown, figuras, marcadores de página e registro de versão. Automatizar clique na página é só contorno temporário, mais frágil.

## Figuras e privacidade

Figura separada não basta: cada figura guarda arquivo, número, legenda, página, trecho do texto que a chama e estado de leitura. Quando uma afirmação depender dela, o pacote para a IA inclui a imagem e pede leitura explícita de eixos, grupos, valores e incerteza, sem tratar legenda como se fosse o gráfico. Para documentos com dado pessoal, uma camada tipo Presidio pode detectar e mascarar identificadores em texto e imagem antes de qualquer envio à IA, com revisão humana; isso é privacidade, não leitura científica da figura.

## Compatibilidade com cofre de Markdown

A pasta da Mesa deve guardar informação completa, não só texto corrido: Markdown integral, figuras embutidas no ponto certo e também como arquivos, tabelas em Markdown e CSV quando extraíveis, recorte original da tabela/figura para conferência, legenda, página e PDF original. Links relativos entre Markdown e anexos mantêm a pasta portátil e permitem abrir a mesma coleção no Obsidian depois, sem migração nem duplicação. Obsidian é vista opcional; a Mesa renderiza tabelas e imagens por conta própria.

## Clonar funções, não ferramentas inteiras

Docling pode ser usado/adaptado como componente aberto, respeitando licença do código e dos modelos. A estratégia da Mesa é clonar funções importantes para o lugar certo, sem copiar marca, texto ou código protegido de serviços pagos e sem embutir ferramentas pesadas inteiras: descoberta por citações no agente/entrada; referência no Zotero; conversão no motor/Escrivaninha; estrutura/coordenadas como camada opcional; cartão de citação, selos de cobertura, livro-razão, campos de extração, contraponto e lint na Mesa; cena/contagens no Guia quando fizer sentido. Componente aberto entra como biblioteca auditada ou método recriado, conforme licença e peso.

## Decisão sobre PDFMarkdown e IAs da CAPES

PDFMarkdown é caso de clone de função e descarte da ferramenta: aproveitar lado a lado, figura separada/ligada, tabela preservada, conversão local e Ask any AI, fazendo melhor na Escrivaninha e usando só a Escrivaninha como porta humana. As IAs da CAPES entram no desenho como exploração inicial via Portal/CAFe — LeapSpace, Scopus AI, Embase AI e Engineering Village AI, disponibilidade a confirmar no login dela — nunca como fonte final ou citação. Artigo encontrado por elas só entra na Mesa depois de DOI, PDF, conversão integral e conferência.

## Automação do cadastro no Zotero

Cadastro no Zotero precisa ser automático com freio dela. Fluxo: DOI/título/link entra; agente confere Crossref/OpenAlex/PubMed quando aplicável, deduplica por DOI e título normalizado, cria item numa coleção de entrada do Zotero com metadados, tags de área/origem e nota de proveniência; PDF pode ser anexado quando ela autorizar. Nada entra direto na coleção final sem ela aprovar a fila. A Mesa guarda chave do Zotero, DOI e estado: candidato, cadastrado, duplicado, aprovado, convertido, auditado. Correção/retratação e metadado divergente viram alerta, não sobrescrita silenciosa.

## Modo N.O.M.A.D. / praia offline

A estrutura deve funcionar offline num N.O.M.A.D. ou computador portátil dela, para não parar o trabalho na praia ou sem internet. Antes de sair, sincroniza pacote da Mesa: artigos aprovados, Markdown integral, figuras/tabelas, índice, highlights, texto em construção, fila Zotero e tarefas. Offline ela lê, anota, aprova fila, escreve, revisa flashcards e prepara pacotes de auditoria; conversão local e modelo local entram só se hardware aguentar. Ao voltar, sincroniza mudanças com registro de conflito, sem sobrescrever decisão dela. Busca nova, CAPES, download e IA em nuvem esperam conexão.

## Auditoria local sem perder qualidade

Como a auditoria offline trabalha sobre textos já disponíveis e sincronizados, uso local pode manter qualidade se houver pacote completo, busca exata no Markdown, trecho/página obrigatórios, casos dourados e modelo local testado contra a IA escolhida por ela. Caso difícil, contradição ou baixa confiança fica marcado para revisão com conexão, sem fingir certeza offline.
