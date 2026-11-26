# Etapa 3: Regras de negócio (APROVADA)

Perguntas em aberto resolvidas com as sugestões aprovadas: indicadores só com login; médias móveis de 20 e 50 dias; comparação com IBOV em 12 meses; nada guardado do usuário além do necessário (a confirmar na etapa 4).

Base: `requisitos.md` (etapa 1) e `solucao.md` (etapa 2).

## Escopo de ativos
- **RN01:** o site cobre apenas ações e fundos imobiliários listados na B3, além de títulos públicos do Tesouro Direto e índices de referência (Selic, CDI, IPCA).
- **RN02:** CDB, LCI, LCA e debêntures não são exibidos. Não há fonte pública de ofertas.
- **RN03:** derivativos, "outros ativos" e dados de mercado agregados ficam fora do MVP.

## Postura (sem recomendação)
- **RN04:** o site nunca exibe "compre", "venda", "recomendado", "melhor" ou ranking de oportunidades.
- **RN05:** não existe botão de ordem, de compra ou de venda, nem link direto para corretora.
- **RN06:** sinais técnicos (ex.: cruzamento de médias) são descritos como fatos, nunca como sinal de ação.

## Origem e atualização dos dados
- **RN07:** todo dado exibido mostra fonte e data de referência.
- **RN08:** balanços e indicadores de ações usam dados da CVM e mostram o período (trimestre ou ano) do balanço.
- **RN09:** informes de FII mostram o mês de referência. A defasagem é explicada na tela.
- **RN10:** Selic, CDI e IPCA mostram a data da última atualização do Banco Central.
- **RN11:** cotações mostram horário de referência e a indicação de atraso.
- **RN12:** cotação fictícia só existe no protótipo local. Qualquer versão publicada usa fonte licenciada.

## Dados ausentes
- **RN13:** dado indisponível aparece como "n/d", com motivo quando possível. Nunca aparece como zero ou como valor antigo sem aviso.
- **RN14:** P/L negativo ou inexistente aparece como "n/d", com explicação em linguagem simples.
- **RN15:** ativo sem balanço (ex.: empresa recém-listada) mostra apenas os dados disponíveis, com aviso.
- **RN16:** código não encontrado na B3 mostra "ativo não encontrado", sem sugestões de compra.

## Sem login
- **RN17:** mostra cotação e gráfico (quando houver fonte), dados básicos da empresa ou fundo e a lista de principais ativos.
- **RN18:** Renda Fixa mostra apenas as taxas públicas e o Tesouro Direto.

## Com login (cadastro com e-mail e senha)
- **RN25:** cadastro exige e-mail e senha. A senha nunca é guardada em texto puro, e o sistema pede confirmação do e-mail antes de liberar o login.
- **RN26:** recuperação de senha por link enviado ao e-mail, com validade curta.
- **RN27:** após um número de tentativas erradas, o acesso é bloqueado por um tempo.
- **RN19:** análise fundamentalista: P/L, P/VP, dividend yield, ROE e dívida líquida/patrimônio. Cada indicador mostra a fórmula.
- **RN20:** resumo técnico simples: médias móveis e volume, sempre descritivos (RN06).
- **RN21:** comparação com o IBOV dentro da página da ação, no mesmo período.
- **RN22:** modo didático: cada indicador tem explicação curta, exemplo e limitações.
- **RN23:** o login não libera conteúdo de recomendação, porque ela não existe no produto (RN04).

## Aviso legal
- **RN24:** aviso de que o conteúdo é informativo e não constitui recomendação de investimento, em todas as páginas com dados.

## Perguntas em aberto (para decidir antes de fechar a etapa 3)
1. **Indicadores sem login:** quais aparecem sem login? Sugestão: só dados básicos, e indicadores ficam no login.
2. **Parâmetros técnicos:** qual período das médias móveis? Sugestão: 20 e 50 dias.
3. **Comparação com IBOV:** qual período padrão? Sugestão: 12 meses.
4. **Dados pessoais no login:** o que guardar além de nome, e-mail e senha (criptografada)? Sugestão: nada além disso, a confirmar na etapa 4.
