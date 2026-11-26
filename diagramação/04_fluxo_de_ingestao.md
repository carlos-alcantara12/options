# 4. Ingestão de dados

Fluxograma da ingestão e distribuição dos dados, em Mermaid. Pode ser visualizado no GitHub, no GitLab, no Notion, no Obsidian ou em https://mermaid.live.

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
