# Etapa 5: Modelagem (RASCUNHO)

Base: `regras.md` (etapa 3) e `riscos.md` (etapa 4).

## Entidades

### Usuario
Pessoa que se cadastra para acessar o conteúdo com login (RN25 a RN27).
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | chave primária |
| nome | texto | |
| email | texto | único; exige confirmação (RN25) |
| senha_hash | texto | nunca em texto puro (RN25) |
| email_confirmado | booleano | |
| tentativas_falhas | inteiro | zera ao logar com sucesso (RN27) |
| bloqueado_ate | data/hora | nulo se não bloqueado (RN27) |
| criado_em | data/hora | |

### TokenRecuperacao
Link de redefinição de senha (RN26).
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | |
| usuario_id | referência a Usuario | |
| hash_token | texto | o token não é guardado em texto puro |
| expira_em | data/hora | validade curta (RN26) |
| usado_em | data/hora | nulo se ainda não usado |

### Fonte
Origem de cada dado exibido (RN07).
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | |
| nome | texto | ex.: CVM, Banco Central, Tesouro Nacional, brapi (protótipo), fonte licenciada |
| tipo | enumeração | publica, licenciada, protótipo |
| url_ou_referencia | texto | |

### Ativo
Item negociado ou de referência. Subtipos: ação, FII, título do Tesouro, índice.
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | |
| codigo | texto | ex.: PETR4, MXRF11, IBOV. Único (RN16) |
| tipo | enumeração | acao, fii, titulo_tesouro, indice |
| nome | texto | |
| setor | texto | ações e FII |
| ativo_na_b3 | booleano | RN01 |

### Balanco (ações)
Dados da CVM por período (RN08).
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | |
| ativo_id | referência a Ativo (ação) | |
| periodo | texto | ex.: 2026-T3 ou 2025-ANUAL |
| receita_liquida, lucro_liquido, patrimonio_liquido, divida_liquida, dividendos_pagos | número | valores do balanço |
| fonte_id | referência a Fonte | |
| atualizado_em | data | data da coleta |

### InformeFII
Dados mensais do fundo, publicados na CVM (RN09).
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | |
| ativo_id | referência a Ativo (FII) | |
| mes_referencia | texto | ex.: 2026-10 |
| valor_patrimonial_cota, dividend_yield_mes, vacancia, patrimonio_liquido | número | |
| fonte_id | referência a Fonte | |

### Cotacao
Preço de um ativo em um instante (RN11, RN12).
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | |
| ativo_id | referência a Ativo | |
| preco | número | |
| horario_referencia | data/hora | |
| atraso_minutos | inteiro | 30 no MVP (decisão da etapa 2) |
| simulada | booleano | true no protótipo (RN12) |
| fonte_id | referência a Fonte | |

### IndicadorMacro
Séries públicas de Selic, CDI e IPCA (RN10).
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | |
| nome | enumeração | selic, cdi, ipca |
| data_referencia | data | |
| valor | número | |
| fonte_id | referência a Fonte | Banco Central |

### TituloTesouro
Títulos do Tesouro Direto (RN18).
| Campo | Tipo | Observação |
|---|---|---|
| id | identificador | |
| nome | texto | ex.: Tesouro Selic 2029 |
| tipo | enumeração | pos_fixado, inflacao, prefixado |
| vencimento | data | |
| taxa | número | |
| preco_unitario | número | |
| data_referencia | data | |
| fonte_id | referência a Fonte | Tesouro Nacional |

## Relacionamentos
- Usuario 1 — N TokenRecuperacao.
- Ativo 1 — N Balanco (quando for ação).
- Ativo 1 — N InformeFII (quando for FII).
- Ativo 1 — N Cotacao.
- Fonte 1 — N (Balanco, InformeFII, Cotacao, IndicadorMacro, TituloTesouro). Todo dado tem uma fonte (RN07).
- Ativo (índice IBOV) 1 — N Cotacao, usado na comparação da RN21.

## Decisões de modelagem
- **Sem tabela de carteira ou favoritos:** não estão no escopo.
- **Sem tabela de recomendação ou ordem:** reforça RN04 e RN05 no próprio modelo.
- **Campo `simulada` em Cotacao:** impede que dado fictício seja publicado sem marcação (RN12).
- **Campo `atraso_minutos`:** registra o atraso em cada cotação, para a tela mostrar (RN11).
- **Campo `periodo` e `mes_referencia`:** deixam explícita a defasagem dos dados (RN08, RN09).
- **Senha e token em hash:** nenhum dado sensível em texto puro (RN25, RN26).

## Decisões validadas
1. **Histórico de cotações:** sim, com fechamento diário e limite de 5 anos. Sem cotação intradiária.
2. **Balanços:** só os campos usados pelos indicadores de RN19.
3. **Volume:** cerca de 1 milhão de linhas para 500 ativos e 5 anos. Qualquer banco relacional atende.
- Se a fonte licenciada não permitir armazenar histórico, o modelo de Cotacao muda.
