# Clones visuais próprios — “Clona more” (2026-12-21)

Pacote publicado neste repositório com autorização da Érica em 2026-12-21, sem instalação. Preview mobile autocontido em `preview.html`, com zero biblioteca externa, zero fonte externa e zero imagem externa.

## Fontes de inspiração

Referências trazidas pela Érica nos três links do X de 2026-12-21 e fichadas em ficha na biblioteca de referências do Drive:

- Hover.dev — https://www.hover.dev/
- Paper Shaders — https://shaders.paper.design
- Evil Charts — https://evilcharts.com
- Navbar Gallery — https://navbar.gallery
- CTA.gallery — https://cta.gallery
- Landingfolio — https://landingfolio.com

Licença não presumida: onde a página inicial não declarava licença, a ficha registrou isso. Este pacote não copia código, texto, asset, marca, screenshot nem layout protegido dessas fontes. Recria apenas funções e princípios gerais de interface, com desenho, textos e código próprios.

## O que foi recriado

1. **Efeitos hover e toque** — botões grandes que levantam no hover/foco, sublinham, ondulam no toque e apertam sem esconder ação atrás de mouse. Chips de seleção única com estado `aria-pressed`.
2. **Fundo shader/canvas leve** — manchas de luz próprias em canvas 2D, três climas trocáveis, botão de pausa, fallback em degradê CSS, canvas removido com `prefers-reduced-motion` e um fundo só no hero.
3. **Gráficos animados acessíveis** — barras, linha SVG que se desenha e rosca com centro legível. Valores escritos, cor nunca como única pista, `role="img"` com descrição e tabela de dados equivalente. Dados marcados como exemplo.
4. **Padrões de navbar** — topo compacto para PC, barra de polegar fixa para celular e chips roláveis para muitas áreas. Regra preservada: cada aba leva a um lugar próprio com função própria.
5. **CTA honesto** — três variantes próprias: escura, pôr do sol e papel. Uma ação principal, uma secundária, texto direto e nenhum truque de conversão.
6. **Landing section** — três climas próprios: editorial com números de prova, cena com estante/lanterna desenhada em CSS e cartões de prova pergunta-resposta.
7. **Painel de detalhe** — folha inferior com no máximo metade da tela (`max-height:50dvh`), botão Recolher visível e conteúdo por baixo alcançável ao fechar.

## Como usar

- **Mesa de Evidências:** barra de polegar Cena/Busca/Auditoria/Artigos, chips de área, gráfico de triagem sem IA × IA × revisão com tabela, botão grande de decisão e painel metade da tela.
- **Guia do Mestrado:** cena com função, landing editorial para o jornal de literatura, fundo leve só na capa e navegação em que aba promete lugar e lugar entrega função.
- **Escrivaninha:** CTA honesto, toggle claro de movimento/voz, microinteração curta que não atrasa conversão e foco visível para teclado.

Para levar qualquer peça a projeto: copiar só o trecho necessário do preview, trocar textos e dados de exemplo pelos reais, conferir contraste e testar com toque real no aparelho da Érica antes de publicar.

## Limites

- Preview demonstrativo, não biblioteca pronta nem componente de produção.
- Gráficos usam dados de exemplo; figura de evidência científica exige eixo, escala, legenda, fonte e versão estática conferidos.
- Fundo canvas é clima, não textura de papel nem shader WebGL; se um dia precisar de shader de verdade, auditar licença do pacote antes de embutir.
- Hover continua sem existir no celular: toda ação importante precisa funcionar por toque e teclado.
- Prova feita em viewport mobile emulado; aceite final é toque real no aparelho dela.
