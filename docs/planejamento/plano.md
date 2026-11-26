# Etapa 7: Plano de ação (RASCUNHO)

Base: etapas 1 a 6. Equipe: uma pessoa (Carlos), por isso o plano prioriza o mínimo viável e a ordem em que cada fase destrava a seguinte (ver R12 em `riscos.md`).

Regra geral: nenhuma fase avança para publicação antes da fase de revisão legal (Fase 5).
Ambiente local: enquanto o site estiver em localhost, todos os dados de cotação são fictícios (RN12). Dados reais de CVM, Banco Central e Tesouro entram desde a Fase 1.

## Fases

### Fase 1: Fundação de dados
Objetivo: banco criado e primeiros dados públicos carregados.
- Criar o banco com o modelo de `modelo.md`.
- Ingestão de balanços de ações (CVM, dados abertos), só com os campos de RN19.
- Ingestão de informes mensais de FII (CVM).
- Ingestão de Selic, CDI e IPCA (Banco Central) e de títulos do Tesouro Direto.
- Cada registro grava a fonte e a data de referência (RN07).

**Pronto quando:** os dados de uma amostra de ações e FII batem com o documento original da CVM.

### Fase 2: Autenticação
Objetivo: cadastro e login funcionando com segurança básica.
- Cadastro com e-mail e senha, senha em hash (RN25).
- Confirmação de e-mail (RN25).
- Login, bloqueio após tentativas erradas (RN27).
- Recuperação de senha com link de validade curta (RN26).
- Mensagem genérica de erro no login (ver `diagramas.md`).

**Pronto quando:** os cinco fluxos funcionam em ambiente local e foram testados com senha errada, link expirado e link reutilizado.
**Depende de:** estudo de segurança de cadastro e senha (R07).

### Fase 3: Telas públicas
Objetivo: as abas acordadas, com dados reais das fases 1 e 2 e cotações simuladas.
- Cotações (tela principal), com cotações simuladas (RN12).
- Ações: lista com filtros e página do ativo.
- Fundos Imobiliários: aba própria (resolve a âncora `#fii` pendente).
- Renda Fixa: só Selic, CDI, IPCA e Tesouro Direto (RN18).
- Índices: aparecem só como comparação na página do ativo (RN21).
- Aviso legal em todas as páginas com dados (RN24).

**Pronto quando:** todas as telas seguem as regras RN01 a RN18 e RN24, e nenhum texto usa "compre", "venda" ou "recomendado" (RN04).

### Fase 4: Análise e modo didático (com login)
Objetivo: a parte de análise, que é o diferencial.
- Indicadores fundamentalistas com fórmula visível (RN19).
- Resumo técnico descritivo: médias de 20 e 50 dias e volume (RN20, RN06).
- Modo didático: explicação, exemplo e limitação de cada indicador (RN22).
- Decidir a seção "Entenda os conceitos" da home (público ou login).

**Pronto quando:** os textos didáticos revisados e nenhum sinal de compra ou venda aparece.

### Fase 5: Revisão legal e de privacidade
Objetivo: fechar os riscos que dependem de parecer externo.
- Parecer jurídico sobre R01 (limite entre análise e recomendação) e R10 (uso da marca B3).
- Política de privacidade e termos de uso (R08 e pergunta sobre aceite no cadastro).
- Revisão do aviso legal (RN24) com base no parecer.

**Pronto quando:** parecer recebido e textos ajustados. Esta fase bloqueia a publicação.

### Fase 6: Fonte licenciada de cotações
Objetivo: trocar as cotações simuladas por dados reais.
- Escolher o provedor (B3 ou distribuidor autorizado) e confirmar atraso de 30 minutos e exibição da marca.
- Assinar contrato e integrar.
- Gravar `simulada = falso` apenas nos registros vindos da fonte licenciada (modelo).

**Pronto quando:** cotações reais aparecem e a licença cobre o uso público.
**Bloqueia:** publicação com cotações (R02).

### Fase 7: Publicação do MVP
- Revisão final dos riscos da etapa 4.
- Publicar, com as cotações da fase 6 ou, se ainda não houver licença, sem a aba de cotações.

## Ordem e dependências

Ordem ajustada (decisão do autor): dados reais ficam para depois. Telas e análise são construídas primeiro, com dados fictícios em localhost.

```
Fase 2 → Fase 3 → Fase 4 → Fase 1 → Fase 5 → Fase 7
                                   ↘ Fase 6 ↗
```

A Fase 1 (dados reais) é obrigatória antes da publicação, porque dado fictício não pode ir ao ar (RN12).

A Fase 6 pode começar em paralelo, mas só bloqueia a publicação das cotações.

## Pontos para decidir antes de começar
1. **Prazo (decidido):** MVP no ar até 31/12. Com um desenvolvedor e a Fase 5 dependendo de parecer externo, o risco de não cumprir a data é alto. Por isso o parecer jurídico deve ser pedido já na Fase 1.
2. **Aceite de termos no cadastro:** entra na Fase 2 ou na Fase 5?
3. **Sem licença de cotações:** o MVP pode ser publicado sem a aba de cotações? Sugestão: sim, com Ações, FII e Renda Fixa.
4. **Ordem de prioridade (decidido):** começar pela autenticação (Fase 2) e pelas telas (Fase 3), com dados fictícios. A Fase 1 de dados reais fica para antes da publicação.
5. **Dados em localhost (decidido pelo autor):** enquanto o site estiver em localhost, os dados de mercado são simulados (`python manage.py simular_mercado`, só com `DJANGO_DEBUG=1`). Isso vale para cotações, balanços e informes de FII.
6. **Orçamento de licença (decidido pelo autor):** só depois que todo o escopo do site estiver pronto. Não há pedido de orçamento antes disso.
