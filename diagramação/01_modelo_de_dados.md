# 1. Modelo de dados

Diagrama entidade-relacionamento (ER) do banco de dados, em Mermaid. Pode ser visualizado no GitHub, no GitLab, no Notion, no Obsidian ou em https://mermaid.live.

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
