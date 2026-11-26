# Etapa 6: Diagramação (CONCLUÍDA, revisada em 2026-11-26)

Revisão contra `options_home.html` e `solucao.md`:
- Rótulos com dois-pontos entre aspas, para o Mermaid renderizar.
- Mapa de telas inclui "Índices em destaque" (referência, sem aba própria) e "Entenda os conceitos" (decisão de público ou login ainda pendente).
- Botão de entrada renomeado para "Entrar / Criar conta", como na home.

Base: `regras.md`, `solucao.md` e `modelo.md`.

## 1. Modelo de dados (entidades e relações)

```mermaid
erDiagram
    USUARIO ||--o{ TOKEN_RECUPERACAO : possui
    ATIVO ||--o{ BALANCO : "tem (ações)"
    ATIVO ||--o{ INFORME_FII : "tem (FII)"
    ATIVO ||--o{ COTACAO : "tem"
    FONTE ||--o{ BALANCO : origina
    FONTE ||--o{ INFORME_FII : origina
    FONTE ||--o{ COTACAO : origina
    FONTE ||--o{ INDICADOR_MACRO : origina
    FONTE ||--o{ TITULO_TESOURO : origina

    USUARIO {
        int id
        string nome
        string email
        string senha_hash
        bool email_confirmado
        int tentativas_falhas
        datetime bloqueado_ate
    }
    TOKEN_RECUPERACAO {
        int id
        int usuario_id
        string hash_token
        datetime expira_em
        datetime usado_em
    }
    ATIVO {
        int id
        string codigo
        string tipo
        string nome
        string setor
    }
    BALANCO {
        int id
        int ativo_id
        string periodo
        decimal lucro_liquido
        decimal patrimonio_liquido
        decimal divida_liquida
        int fonte_id
    }
    INFORME_FII {
        int id
        int ativo_id
        string mes_referencia
        decimal vp_cota
        decimal dividend_yield_mes
        decimal vacancia
        int fonte_id
    }
    COTACAO {
        int id
        int ativo_id
        date data
        decimal fechamento
        bool simulada
        int fonte_id
    }
    INDICADOR_MACRO {
        int id
        string nome
        date data_referencia
        decimal valor
        int fonte_id
    }
    TITULO_TESOURO {
        int id
        string nome
        string tipo
        date vencimento
        decimal taxa
        decimal preco_unitario
        date data_referencia
        int fonte_id
    }
    FONTE {
        int id
        string nome
        string tipo
    }
```

## 2. Mapa de telas e navegação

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

## 3. Fluxo de cadastro e login

```mermaid
sequenceDiagram
    actor U as Usuário
    participant S as Site
    participant B as Banco
    participant E as E-mail

    U->>S: Preenche nome, e-mail e senha
    S->>B: Grava usuário com senha em hash
    S->>E: Envia link de confirmação
    U->>S: Clica no link
    S->>B: email_confirmado = true
    U->>S: Login com e-mail e senha
    alt senha correta
        S->>B: Zera tentativas_falhas
        S-->>U: Acesso liberado
    else senha errada
        S->>B: Incrementa tentativas_falhas
        opt limite atingido
            S->>B: Define bloqueado_ate
        end
        S-->>U: Mensagem genérica de erro
    end
    U->>S: Esqueci a senha
    S->>E: Envia link com token de validade curta
```

## 4. Fluxo de dados (ingestão)

```mermaid
flowchart LR
    CVM["CVM dados abertos"] --> Ing["Ingestão agendada"]
    BCB["Banco Central SGS"] --> Ing
    TN["Tesouro Nacional"] --> Ing
    Lic["Fonte licenciada: cotações"] -.futuro.-> Ing
    Ing --> Val["Validação e normalização"]
    Val --> DB[("Banco de dados")]
    DB --> API["Camada de consulta"]
    API --> Site["Site"]
```

## Observações
- **Fluxo de cotações tracejado:** só entra depois de contrato com fonte licenciada (R02). No protótipo, cotações são simuladas (RN12).
- **Mensagem genérica de erro no login:** não revela se o e-mail existe, para evitar enumeração de contas.
- **Ativos sem login:** o mapa mostra que a análise completa e o modo didático ficam atrás do login (RN17 e RN19).
- **"Entenda os conceitos":** tracejado porque a decisão de público ou login ainda não foi tomada.

## Pontos para validar
1. A seção "Entenda os conceitos" fica pública ou só para logados?
2. O fluxo de cadastro precisa de aceite de termos de uso?
