# options

Um lugar onde o investidor pode visualizar e entender seus investimentos sem complicação. O site reúne, em uma só tela, informações que hoje estão espalhadas em vários sites e explica cada uma em linguagem simples.


## Para quem é

Pessoas físicas, no Brasil, que estão começando a investir ou querem entender melhor o que já têm.

## Problemas que o site resolve

- **Informação espalhada:** para entender um único ativo, hoje é preciso visitar vários sites. O options reúne o essencial em um só lugar.
- **Linguagem difícil:** termos como P/L, dividend yield e vacância são pouco explicados. O modo didático explica cada um com exemplo e limitações.
- **Dados sem origem ou data:** muitas telas não mostram de onde vem a informação nem quando foi atualizada. Aqui, todo dado mostra fonte e data de referência.
- **Dado ausente disfarçado:** quando um indicador não existe, a tela pode mostrar um espaço em branco ou um valor sem explicação. Aqui aparece "n/d", com o motivo quando possível.
- **Falta de contexto:** um número isolado diz pouco. O site permite comparar um ativo com o Ibovespa no mesmo período.
- **Informação misturada com recomendação:** o options separa o que é dado do que seria uma opinião de compra ou venda, e não faz a segunda coisa.

## O que o site oferece

**Sem login**
- Busca por código de ação ou fundo imobiliário (ex.: PETR4).
- Dados básicos do ativo e gráfico.
- Abas de Ações, Fundos Imobiliários e Renda Fixa.
- Renda fixa pública: Selic, CDI, IPCA e títulos do Tesouro Direto.

**Com login (cadastro com e-mail e senha)**
- Análise fundamentalista, com a fórmula de cada indicador: P/L, P/VP, dividend yield, ROE e dívida líquida sobre patrimônio.
- Resumo técnico descritivo: médias móveis e volume.
- Comparação do ativo com o Ibovespa.
- Modo didático: explicação, exemplo e limitações de cada indicador.

## Princípios

- **Sem recomendação:** o site não diz "compre", "venda" ou "recomendado", e não tem botão de ordem.
- **Dados públicos:** o MVP mostra apenas dados oficiais ou já públicos (CVM, Banco Central e Tesouro Nacional).
- **Origem e data visíveis:** todo dado mostra fonte e data de referência.
- **Sem coleta do site da B3:** os termos de uso da B3 proíbem coleta automatizada.

## Fora do escopo

- Corretora, compra e venda, e custódia de recursos.
- Derivativos, opções binárias e CFD.
- CDB, LCI, LCA e debêntures.
- Cotações em tempo real ou com atraso, enquanto não houver fonte licenciada.

## Dados

| Dado | Fonte | Situação |
|---|---|---|
| Balanços de ações | CVM (dados abertos) | Previsto no MVP |
| Informes mensais de FII | CVM | Previsto no MVP |
| Selic, CDI e IPCA | Banco Central (SGS) | Previsto no MVP |
| Títulos do Tesouro Direto | Tesouro Nacional | Previsto no MVP |
| Cotações de ações e FII | Fonte licenciada | Pendente de contrato |

No protótipo, as cotações são simuladas e não representam preços reais.

## Status

Planejamento. O código ainda não foi iniciado.

| Etapa | Situação |
|---|---|
| 1. Coleta de requisitos | Concluída (`requisitos.md`) |
| 2. Solução | Concluída (`solucao.md`) |
| 3. Regras de negócio | Aprovada (`regras.md`) |
| 4. Controle de riscos | Rascunho (`riscos.md`) |
| 5. Modelagem | Rascunho (`modelo.md`) |
| 6. Diagramação | Concluída (`diagramas.md`) |
| 7. Plano de ação | Rascunho (`plano.md`) |
| 8. Desenvolvimento | Não iniciado |

## Documentação

| Arquivo | Conteúdo |
|---|---|
| `requisitos.md` | Problema, público e escopo |
| `solucao.md` | Solução, abas e decisões de dados |
| `regras.md` | Regras de negócio |
| `riscos.md` | Matriz de riscos |
| `modelo.md` | Entidades e campos do banco |
| `diagramas.md` | Modelo de dados, mapa de telas, login e ingestão |
| `plano.md` | Fases de implementação e dependências |

Protótipos visuais, para referência de layout: `options_home.html` (tela inicial) e `b3_grafico_dark.html` (tela de cotações).

## Pontos em aberto

- Seção "Entenda os conceitos": pública ou só para logados.
- Aceite de termos de uso no cadastro.
- Parecer jurídico sobre o limite entre análise e recomendação, e sobre o uso da marca B3.
- Fonte licenciada de cotações.

## Tecnologia prevista

Backend em Python com Django e Django REST Framework. Frontend em HTML, CSS e JavaScript. Banco de dados relacional. A escolha ainda será confirmada na etapa 8.

## Aviso legal

Este projeto está em fase de estudo. Antes de qualquer publicação, o conteúdo precisa de revisão jurídica sobre a distinção entre análise e recomendação de investimento, conforme as regras da CVM.
