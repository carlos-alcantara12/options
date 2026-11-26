# 2. Mapa de telas

Fluxograma da navegação do site, em Mermaid. Pode ser visualizado no GitHub, no GitLab, no Notion, no Obsidian ou em https://mermaid.live.

```mermaid
flowchart LR
    Inicio["Início: Cotações"] --> Busca["Busca por código"]
    Inicio --> Acoes["Aba Ações"]
    Inicio --> FII["Aba Fundos Imobiliários"]
    Inicio --> RF["Aba Renda Fixa"]
    Inicio --> Indices["Índices em destaque (referência)"]
    Inicio -.-> Conceitos["Entenda os conceitos (público ou login: pendente)"]
    Busca --> Pagina["Página do ativo"]
    Acoes --> Pagina
    FII --> Pagina
    Pagina --> Comparacao["Comparação com IBOV"]
    Pagina --> Analise{"Logado?"}
    Analise -- "não" --> Basico["Dados básicos e gráfico"]
    Analise -- "sim" --> Completa["Análise fundamentalista + resumo técnico"]
    Completa --> Didatico["Modo didático"]
    Inicio --> Login["Entrar / Criar conta"]
    Login --> Cadastro["Cadastro: nome, e-mail, senha"]
    Cadastro --> Confirma["Confirmação de e-mail"]
    Login --> Recupera["Recuperar senha"]
    RF --> Publico["Selic, CDI, IPCA e Tesouro Direto"]
```
