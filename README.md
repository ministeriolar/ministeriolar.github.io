# LAR Diário

Plano de leitura bíblica anual em ordem cronológica (plano do Projeto Timóteo): a Bíblia inteira em um ano, de 1 a 3 leituras por dia.

App web instalável (PWA). O progresso fica salvo no aparelho de cada pessoa e, para quem entra com Google, também na conta, aparecendo em qualquer aparelho.

O login usa o Firebase (Authentication + Firestore). A configuração fica na linha `FIREBASE_CONFIG` do `index.html`; com `null`, o app funciona só no aparelho, sem login.

- Android (Chrome): abra o link e toque em "Instalar app".
- iPhone/iPad (Safari): Compartilhar > "Adicionar à Tela de Início".

## Diretrizes teológicas

Todo texto novo do app (estudos, devocionais, legendas, incentivos) segue o arquivo `diretrizes-teologicas.md`, enviado pelo Ministério LAR.

## Versículos da arte do status

`versiculos.json` tem até 3 versículos por dia, tirados das leituras daquele dia, da **Bíblia Livre (BLIVRE)**, Copyright © Diego Santos, Mario Sérgio e Marco Teles, licença [Creative Commons Atribuição 3.0 Brasil](https://creativecommons.org/licenses/by/3.0/br/). A escolha foi automática e pode ser revisada pela igreja.
