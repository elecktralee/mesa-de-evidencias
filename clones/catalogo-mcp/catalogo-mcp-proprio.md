# Catálogo MCP próprio — mapa de peças, nada instalado

Regra: MCP é código executável com acesso. Nenhum item abaixo foi instalado,
conectado ou autorizado. Antes de qualquer uso: conferir licença na fonte,
fixar versão, escopo mínimo, prova em pasta descartável, registro de como
desfazer e sim explícito da Érica.

| Função | Peça de referência | Risco principal | Escopo mínimo se um dia testar | Prova isolada exigida |
|---|---|---|---|---|
| Coleta web p/ texto limpo | firecrawl-mcp-server | chave, custo, scraping indevido | 1 domínio público, sem login | página descartável, saída conferida |
| Navegador controlado | playwright-mcp | sessão logada, clique irreversível | perfil isolado, sem conta dela | site de teste, só leitura |
| Docs atualizadas | context7 | fonte errada virar fato | biblioteca nomeada | comparar com doc oficial |
| Repos/issues/PRs | github-mcp-server | escrita em repo | leitura, 1 repo | repo descartável |
| Conectar apps | composio | acesso amplo a contas | 1 app, leitura | conta de teste |
| Catálogo oficial/comunidade | modelcontextprotocol/servers, awesome-mcp-servers | item malicioso no catálogo | só consulta | n/a, referência |
| Memória longo prazo | mem0 | dado pessoal em nuvem | local, sem dado sensível | notas sintéticas |
| Memória em grafo temporal | graphiti | inferência virar fato | local, proveniência obrigatória | casos dourados |
| Agente com memória | letta | autonomia sem freio | sem ferramentas externas | tarefa fechada |
| Notificação push | ntfy | spam, vazamento em tópico público | tópico privado, sem dado | mensagem de teste |
| Equipe de agentes | crewAI | custo e loop | 2 agentes, teto de passos | tarefa sintética |
| Orquestração | langgraph | complexidade | fluxo pequeno desenhado | retomada após falha |
| Algoritmo do X | x-algorithm | leitura como verdade atual | só referência | n/a |

Fora: trading e mercados de previsão, sem relação com Mesa/coleta.
Licenças: todas a conferir item a item na fonte antes de qualquer teste;
este catálogo não afirma licença de nenhum item.
