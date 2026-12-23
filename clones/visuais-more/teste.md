# Teste do preview — clones visuais próprios (2026-12-21)

## Conferido por script local

- `preview.html`: 24.457 bytes, 1 bloco `<script>`, 0 `<link>`, 0 `<img>`, 0 URL externa. Zero biblioteca externa.
- Sintaxe JavaScript validada com `new Function` no Node: ok.
- Viewport mobile declarado (`width=device-width, initial-scale=1`) e `box-sizing:border-box` global.
- Auditoria de largura para 390px: nenhuma largura fixa de conteúdo acima de 390px; valores maiores encontrados são `max-width` de contêiner e media queries de PC. `overflow-x:hidden` no corpo, grades em `1fr` no celular e barra de gráfico 92px + flexível + 44px cabendo na tela.
- Alvos de toque: botões 56px, barra de polegar 56px, toggle 52px, resumo da tabela 52px, chips 48px de altura mínima.
- Painel de detalhe com `max-height:50dvh` e botão Recolher.
- `prefers-reduced-motion`: canvas do fundo removido, transições anuladas, linha do gráfico já desenhada.
- Gráficos com valor escrito, descrição `role="img"` e tabela de dados equivalente.

## Limite declarado

Screenshot em Chromium headless não rodou neste ambiente: o binário parou na política de domínio WebGL do ambiente antes de abrir a página. Portanto a prova é auditoria estática em largura mobile de 390px, não captura emulada. Aceite final continua sendo toque real no aparelho da Érica: abrir o preview, tocar botões, pausar movimento, animar gráficos, abrir e recolher o painel.
