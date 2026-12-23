# Mesa de Evidências — para o Albert

Versão corrigida em 21/12/2026, depois das correções da Érica antes de enviar. Substitui a versão anterior deste arquivo, que começava pelo meio e não explicava ponto de partida, automação, correspondência página/figura/tabela nem busca local antes da IA. Nada foi enviado ao Albert por aqui.

## Bolhas separadas para WhatsApp

Copiar uma bolha de cada vez. Cada bloco entre linhas é uma mensagem.

---

Bom dia, Albert. Queria te mostrar uma ideia que estou desenhando para trabalhar com artigos e ver se você mudaria ou acrescentaria alguma coisa. Também quero saber o que não ficar claro.

---

A ideia se chama, por enquanto, Mesa de Evidências. Ela parte de um trabalho com fontes. Pode ser um texto que já existe e precisa de verificação, como artigo que o Aparecido mandou, minha dissertação, tese de alguém próximo ou texto que eu vá revisar. Também pode ser um tema ainda sem texto completo, em que primeiro preciso organizar os artigos e as evidências.

---

Eu já tenho a Escrivaninha, que converte PDF em Markdown com original e resultado lado a lado. A Mesa organiza os passos depois da conversão. Converter manualmente continua possível, mas a ideia é ela fazer o caminho repetitivo sozinha: eu jogo PDF, DOI, título ou link numa entrada, ela confere duplicata, prepara cadastro no Zotero para eu aprovar em lote, baixa PDF quando houver, chama o mesmo motor da Escrivaninha por script e deixa Markdown, figuras e tabelas prontos.

---

Cada artigo fica guardado uma vez só, com DOI, referência, chave do Zotero quando houver, PDF, Markdown, figuras, tabelas e estado de leitura. Dá para abrir a coleção por área, por tema ou por trabalho, sem copiar arquivo. Por exemplo, o mesmo artigo pode aparecer na minha dissertação e num texto do Aparecido, mas continua sendo um registro só.

---

Para não trocar página, figura e tabela, cada trecho nasce com endereço: artigo, página do PDF, seção, parágrafo e posição na página. Figura e tabela guardam recorte original, número, legenda, página e trecho do texto que chama aquela figura ou tabela. Se algo não bater, a Mesa marca para conferir e mostra PDF, recorte e Markdown lado a lado. Ela não corrige em silêncio.

---

Antes de qualquer IA, a Mesa faz uma busca local determinística, parecida em espírito com um buscador antigo tipo Aquitador. Para cada afirmação do texto, ela procura nos artigos e devolve: consta literalmente em tal página, consta com outras palavras, não consta nos artigos enviados, consta número parecido mas diferente, ou a fonte citada ainda não foi importada.

---

Só depois disso entra a IA que eu escolher. Ela recebe meu texto, os trechos já localizados, os artigos integrais quando necessário e uma instrução de auditoria. A IA não pode inventar apoio onde a busca prévia não localizou nada.

---

A auditoria separa duas coisas. Primeiro, fidelidade da citação: o artigo sustenta exatamente aquela frase, conferindo resumo, métodos, resultados e discussão. Segundo, sustentação no conjunto: mesmo fiel, aquela citação merece entrar, considerando desenho, população, amostra, medida, limitações, convergência e contraponto.

---

No fim, eu confiro no PDF original e decido. A IA aponta trecho, página e motivo, mas não valida sozinha. Também penso em flashcards ligados à fonte, mapa de conceitos, checagem de retratação e modo offline para trabalhar sem internet.

---

Já existe um protótipo da interface com dados de exemplo. Ele ainda não conecta de verdade com Zotero, agente ou IA fora da tela. Quero validar o desenho antes de transformar em sistema real.

O que eu queria de você: o ponto de partida ficou claro? Você mudaria alguma etapa? Falta alguma função importante? Alguma parte parece complicada demais? Você usaria algo assim no seu trabalho com artigos e simulações? E o que você não entendeu, pode falar sem cerimônia.
