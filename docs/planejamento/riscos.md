# Etapa 4: Controle de riscos (RASCUNHO)

Escala: probabilidade (B/M/A) e impacto (B/M/A). Prioridade = combinação dos dois.

| # | Risco | Prob. | Impacto | Mitigação | Responsável |
|---|---|---|---|---|---|
| R01 | Site ser lido como recomendação de investimento (CVM) | M | A | Regras RN04 a RN06; revisão jurídica de textos e aviso legal (RN24) | Carlos + advogado |
| R02 | Uso de cotações da B3 sem licença (scraping ou redistribuição) | M | A | Nenhuma coleta do site da B3; cotações fora do MVP até contrato | Carlos |
| R03 | Cotação fictícia ou de protótipo publicada por engano | B | A | Ambiente local; checagem antes de publicar; RN12 | Carlos |
| R04 | Dado errado por erro de leitura dos informes da CVM | M | A | Validar amostra contra o balanço original; mostrar fonte e data (RN07) | Carlos |
| R05 | Dado desatualizado tomado como atual pelo iniciante | A | M | Data de referência visível (RN07 a RN11) | Carlos |
| R06 | Iniciante interpretar mal um indicador (ex.: dividend yield alto como garantia) | A | M | Modo didático com limitações (RN22); texto revisado | Carlos |
| R07 | Vazamento de contas e senhas dos usuários (cadastro próprio) | M | A | Senha com hash seguro (RN25); bloqueio após tentativas (RN27); guardar o mínimo (pergunta 4); estudar segurança antes de implementar | Carlos |
| R08 | Descumprimento da LGPD (dados pessoais sem base legal ou sem política) | M | A | Mapear dados coletados; política de privacidade; consentimento claro | Carlos + advogado |
| R09 | Dependência da brapi (mudança de plano, bloqueio ou fim do gratuito) | M | M | Usar só no protótipo; fonte definitiva antes do lançamento | Carlos |
| R10 | Uso do nome e da marca "B3" sem autorização | M | M | Texto que deixa claro que o site não é da B3; revisar atribuição exigida | Carlos + advogado |
| R11 | Escopo crescer para renda fixa privada ou derivativos e aumentar o risco | M | M | Escopo fechado nas regras RN02 e RN03; mudança só com revisão da etapa 2 | Carlos |
| R12 | Sobrecarga de manutenção (ingestão de CVM, atualização de dados) com um desenvolvedor | A | M | Começar pelo mínimo; automatizar a ingestão; documentar | Carlos |
| R13 | Análise técnica virar sinal disfarçado | M | A | RN06; revisão de todo texto gerado | Carlos |

## Riscos que dependem de decisão externa
- **R01 e R10:** precisam de parecer jurídico. Recomendo consultar um advogado especializado em mercado de capitais antes do lançamento.
- **R02:** depende da escolha e do contrato com a fonte de dados (etapa 2, item pendente).
- **R08:** depende do que o login vai armazenar (pergunta 4 da etapa 3).

## Próximos passos
1. Validar as prioridades A e B com você.
2. Parecer jurídico sobre R01 e R10.
3. Estudo de segurança para R07 (cadastro, senha e recuperação de senha).
