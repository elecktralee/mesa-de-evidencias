# Executores tipo T3, fora do T3

Desenho proposto em 2026-12-21, a partir da conversa da Érica: a Mesa teria
experiência próxima à central de modelos do T3 — seletor de executor,
favoritos, modelo, provedor, custo estimado, limite, privacidade e papel —
mas como produto próprio, fora do T3. O T3 não guarda o trabalho científico
da Mesa; a Mesa guarda referências, ocorrências, trechos candidatos, página,
estado da triagem sem IA, retorno estruturado, decisão da pesquisadora e
economia de token. Executor é peça trocável, chamado pela Mesa.

## Papéis propostos

- **Triagem sem IA** — localização, contagem, órfãs e confronto formal,
  determinísticos e locais. É a primeira camada e resolve o grosso.
- **Fila difícil barata** — OpenCode com DeepSeek como executor padrão
  proposto, por já ser conhecido e bem avaliado pela Érica. Recebe pacote
  pequeno: frase, ocorrência, trechos candidatos com página, estado da
  triagem e formato de resposta esperado.
- **Segunda opinião** — outro modelo gratuito (OpenCode ou OpenRouter
  opcional), só quando o primeiro executor discordar da triagem.
- **Caso central ou contraditório** — modelo forte de revisão, escolhido
  por ela, sem a Mesa embutir chave nem depender de um provedor.
- **Criação e interface** — executor criador fora da auditoria científica.

## OpenRouter opcional

OpenRouter com modelos gratuitos entra só como opção futura de automação em
lote, nunca como motor principal: limite diário baixo no gratuito,
disponibilidade variável e privacidade dependente do provedor que roda o
modelo. Regras se um dia entrar: chave fora da página pública e fora deste
repositório, modelo fixado e testado com casos dourados, fallback pago
desligado, teto diário visível, fila esperando ao bater limite e texto
inédito ou sensível só com retenção zero confirmada ou fora do OpenRouter.

## Retorno estruturado

Todo executor devolve Markdown ou JSON com estado — sustenta, sustenta
parcialmente, contradiz, não localizado ou não testou isso — sempre com
trecho literal, página e motivo. A Mesa importa, mostra lado a lado com a
triagem sem IA e espera a decisão da pesquisadora. IA aponta e justifica;
quem valida no PDF original é a pesquisadora.

## Estado

Desenho registrado, ainda sem implementação e sem decisão fechada de
executor padrão. Nada aqui embute API, chave ou custo escondido.
