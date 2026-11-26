# 3. Cadastro e login

Diagrama de sequência do cadastro, da confirmação de e-mail, do login com controle de tentativas e da recuperação de senha, em Mermaid. Pode ser visualizado no GitHub, no GitLab, no Notion, no Obsidian ou em https://mermaid.live.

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
