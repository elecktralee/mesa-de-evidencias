# Mesa offline — desenho futuro

Estado na Fase 1: a Mesa já é local-first no navegador. Coleta, busca, triagem, fila exportável e pacote de executor rodam no aparelho, com estado salvo localmente e exportação JSON/Markdown. Isso não é offline completo: abrir a página ainda depende de ela ter sido carregada/cacheada, pontes externas dependem de rede e login, e sincronização entre aparelhos ainda não existe.

## Pacote praia / N.O.M.A.D.

Antes de sair, montar pacote fechado e exportável:

- trabalho e documento inicial;
- referências, ocorrências, órfãs e decisões;
- artigos aprovados em Markdown integral, figuras, tabelas e recortes;
- índice de referências e highlights;
- fila Zotero e candidatos com prova por perna;
- tarefas e casos difíceis esperando executor;
- registro de versão, origem e hash dos arquivos.

Offline, ela lê, anota, aprova fila, escreve, revisa flashcards e prepara pacotes de auditoria. Busca local e triagem sem IA continuam. Conversão local e modelo local só se o hardware aguentar sem cozinhar bateria. Busca nova, CAPES, download e IA em nuvem esperam conexão.

Ao voltar, sincronizar com registro de conflito visível, sem sobrescrever decisão dela. Conflito vira item de revisão, não merge silencioso.

## O que desenhar depois

- PWA com cache do app e dos dados do pacote praia;
- pasta canônica portátil como fonte de verdade, navegador como vista;
- importação/exportação ZIP do pacote fechado;
- sincronização opcional por Drive/pasta sincronizada, com conflito explícito;
- modelo local testado com casos dourados para fila difícil offline;
- medidor de bateria, armazenamento e tamanho do pacote antes de sair.

Regra: offline não baixa qualidade em silêncio. Sem fonte integral, sem trecho localizado ou sem cobertura declarada, o estado continua não localizado ou parcial.
