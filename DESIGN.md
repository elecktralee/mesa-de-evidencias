# DESIGN.md — Mesa de Evidências (interface em funil)

A prosa abaixo diz o porquê e o que cada elemento não faz. Os valores estão em `:root` de `mesa.html`.

## Intenção

Ferramenta de conferência, usada em sessões longas e com atenção dividida. A interface mostra uma etapa por vez, diz quantos itens entraram e quantos restam, e deixa sempre desfazer. Tom adulto, sem jogo, sem pontuação, sem notificação insistente.

## Valores

| Papel | Claro | Escuro |
|---|---|---|
| Fundo | `#ffffff` | `#151d28` |
| Superfície (campos, opções) | `#eff2f7` | `#222d3f` |
| Selecionado | `#e2f3ea` | `#122949` |
| Tinta | `#14202b` | `#e6edf5` |
| Tinta suave | `#55616f` | `#9fb0c3` |
| Linha fina | `#d7dde6` | `#34435a` |
| Ação principal | `#1f7a4d` (texto branco, 5,4:1) | `#0e6aef` (texto branco) |
| Link | `#1f7a4d` | `#60a5fa` |
| Aviso | `#8a5a00` | `#f0b44c` |
| Alerta | `#a3262a` | `#ff8a8d` |

- Espaçamento só em 4, 8, 16, 24, 32 (e 48, 64 em blocos grandes). Raio externo 16; objeto dentro de cartão usa raio externo menos o respiro.
- Uma família (a do sistema), dois pesos: 400 e 600. Corpo 16/24. Títulos 600.
- Botões em pílula. Rótulo diz o que acontece a seguir ("Verificar referências", "Baixar CSV para o Zotero"), nunca "Enviar".

## Contenção (o que não fazer)

- Cor de ação só no botão principal da etapa e no foco. Nunca em título, metadado ou decoração.
- Laranja e vermelho nunca em botão de avançar. Vermelho só para alerta de dado.
- Sem gradiente, sem brilho atrás de título, sem barra colorida no topo de cartão.
- Sem cartão dentro de cartão. Cartão só onde há ação ou agrupamento distinto; o resto é lista com linha fina.
- Sem animação dentro das etapas. `prefers-reduced-motion` respeitado em tudo.
- Seleção sem borda colorida: muda só o fundo. Contorno de foco (2px) só com teclado, via `:focus-visible`.
- Nenhum estado depende só de cor: cada estado tem palavra.
- Percentual só onde é contagem verificável (ex.: referências dos últimos 5 anos). Nunca probabilidade do veredito.

## Funil e retenção (sem pressão)

- Cada etapa tem sua aba. No topo, o funil: nome, quantos entraram, quantos restam. Etapa concluída fica recolhida com um traço de conferido.
- Uma decisão por tela na Decisão, com atalhos de teclado (1, 2, 3, 4 e Z para desfazer).
- Resumo primeiro, detalhe ao abrir (`<details>`). Uma ação principal por tela.
- Retoma de onde parou: o estado fica salvo no aparelho; o indicador diz "Salvo neste aparelho" ou "Salvando…".
- Fim de etapa mostra o que foi feito em números reais.
- Celular: coluna única, funil recolhido em "Etapa N de 9", barra inferior com Voltar e o próximo passo por extenso. Campos numéricos com `inputmode="numeric"`.

## Marcador de IA

`✦` aparece ao lado de tudo que usa IA (busca, pergunta, resultado). Nome acessível "usa IA". Em toda tela com ✦ há duas saídas: rodar no executor configurado, ou copiar o prompt para colar numa IA paga. A resposta colada volta em campo próprio, e só entra na ficha depois que a pesquisadora confirma.

## Cópia fiel ao código

Toda frase da interface descreve o que o código faz hoje. Consulta a Crossref sai do navegador para a API pública e leva só o DOI ou o texto da referência; PDFs e Markdown de artigos de terceiros ficam no IndexedDB do aparelho e nunca saem dele.
