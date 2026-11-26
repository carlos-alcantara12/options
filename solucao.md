# Etapa 2: Solução (CONCLUÍDA)

Status: etapa 2 concluída. Aviso legal fica para a etapa 4 (riscos).

## Decidido
- **Regra de dados (decisão):** o site mostra apenas dados já públicos e oficiais. Dados de fonte proprietária (cotações da B3) ficam de fora do MVP, salvo quando forem licenciados.
  - **Públicos e oficiais:** balanços e fundamentos de ações (CVM, dados abertos); informes mensais de FII (CVM); Selic, CDI e IPCA (Banco Central); títulos do Tesouro Direto (Tesouro Nacional, dados abertos).
  - **Fora do MVP enquanto não houver licença:** cotações em tempo real ou atrasadas de ações e FII, e o índice IFIX, mesmo vindos de API de terceiros.
  - **Cotações fictícias (decisão):** usadas só para validar layout e fluxo. No protótipo local, não é necessário aviso de "dados simulados". Qualquer versão publicada com cotação fictícia precisa ter o aviso em destaque, e cotação fictícia não vai ao ar em produção.
  - **Exceção de protótipo:** cotações via brapi, apenas para testes internos, não para exibição pública.
  - **Renda fixa privada** (CDB, LCI, debêntures): fora. Não há fonte pública de ofertas.
- Mercado: somente ações da B3.
- Postura: informa e analisa. Não recomenda compra nem venda.
- Dados: atraso de 30 minutos.
  - **Protótipo:** usar a brapi (plano gratuito, atraso de cerca de 30 min). Ela não é distribuidora licenciada da B3 e não oferece SLA, então só serve para protótipo.
  - **Antes do lançamento:** trocar por fonte licenciada (B3 ou distribuidor autorizado). Custo e atraso ainda não confirmados.
  - Confirmar nos termos da brapi se o uso no protótipo está permitido, já que não lemos a página de preços.
- Não extrair dados do site da B3: os termos vedam coleta automatizada, inclusive por IA.
- Sem login: cotações, gráficos e dados básicos da empresa.
- Com login: análise fundamentalista + resumo técnico simples, e modo didático.
- Login próprio, com cadastro de usuário, e-mail e senha (sem login social). Senha armazenada com hash seguro; recuperação de senha por e-mail.
- Escopo do MVP: consolidar as 8 etapas do plano em um MVP.

## Página inicial (referência visual)
Referência: `C:\Users\carlo\Documents\projects\options\b3_grafico_dark.html` (protótipo com tema escuro).

Estrutura da tela de cotações:
- Topo com logo, menu de navegação e campo de busca por ativo (ex.: PETR4).
- Faixa horizontal de cotações dos principais ativos, clicável.
- Área principal: nome da empresa, código, setor, preço, variação, gráfico com tooltip ao passar o mouse, volume e indicadores do dia (abertura, máxima, mínima, volume).
- Coluna lateral: lista de principais ativos, clicável.
- Aviso de dados simulados/atraso em cada tela.

## Ajustes necessários em relação ao protótipo
1. **Renda Fixa:** o protótipo tem uma aba de Renda Fixa com Tesouro, CDB, LCI e debêntures. Isso está fora do escopo acordado (ações da B3). Decidir se sai do MVP.
2. **Dados fictícios:** o protótipo usa dados simulados, inclusive os KPIs da aba "Dados de Mercado" (volume, número de investidores, valor de mercado). Nada disso pode ir para o MVP como dado real.
3. **Índices:** o protótipo tem aba de Índices (IBOV, IBrX, SMLL, IFIX, IDIV). Confirmar se entram no MVP ou só ações.
4. **Aviso legal:** o protótipo já tem avisos ("não representa cotações reais", "não são ofertas nem indicações"). Usar esse padrão no texto final, com a redação revisada na etapa 4.
5. **Período fixo:** o protótipo mostra só "1 dia". Confirmar se o MVP terá seletor de período.

## Abas do MVP (decisão)
- **Cotações:** entra. Tela principal, com busca, gráfico e principais ativos.
- **Ações:** entra. Lista de ações com filtros, leva à página da ação.
- **Fundos Imobiliários (FII):** entra, em aba própria. Dados fundamentalistas via informes da CVM.
- **Renda Fixa:** entra, em aba própria, só com dados públicos (Selic, CDI, IPCA e Tesouro Direto).
- **Índices:** não tem aba própria. Entra como comparação na página da ação.
- **Derivativos:** fora do escopo.
- **Outros Ativos:** fora por enquanto. Não está claro o que inclui na B3.
- **Dados de Mercado:** fora do MVP.

## Pendente
1. Fonte de dados: escolher provedor licenciado e confirmar custo, atraso de 30 minutos e exibição da marca B3.
2. Telas secundárias: confirmar as abas do MVP (sugestão: Cotações e Ações; Índices e Dados de Mercado depois).
3. Texto do aviso legal, em todas as páginas.

## Pendências de ajuste (depois)
- Home (`options_home.html`): manter a seção "Índices em destaque", tratada como referência e não como aba.
- Home: o link `#fii` aponta para uma seção que ainda não existe. Criar a seção ou a tela de fundos imobiliários.

## Revisitar depois
- Login social com Google: adiado. Não usar a conta Gmail do usuário (nem leitura nem integração) nesta fase. Voltar ao tema quando as interesses e pontos do projeto forem atualizados.

## Pontos já levantados para outras etapas
- Etapa 4 (riscos): limite entre análise e recomendação perante a CVM; segurança do cadastro e da senha.
- Diferença entre B3 e produtos de alto risco (opções binárias, CFD): deixar claro no modo didático; não exibir links ou incentivos a esses produtos.
