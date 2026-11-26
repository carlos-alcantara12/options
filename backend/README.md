# Backend (Django + DRF + PostgreSQL)

## Ambiente

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install django djangorestframework "psycopg[binary]"
```

## Variáveis de ambiente

| Variável | Uso |
|---|---|
| `DJANGO_DEBUG=1` | Desenvolvimento. Sem isso, o projeto exige `DJANGO_SECRET_KEY`. |
| `DJANGO_SECRET_KEY` | Segredo (obrigatório fora do modo debug). |
| `DJANGO_ALLOWED_HOSTS` | Hosts separados por vírgula (fora do modo debug). |
| `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Conexão com o banco. |
| `FRONTEND_URL` | Base dos links de e-mail (padrão `http://localhost:5173`). |

## Rodar

```bash
python manage.py migrate
python manage.py simular_mercado        # localhost: TODOS os dados de mercado são fictícios
python manage.py runserver
```

E-mails saem no terminal (backend de console).

**Dados.** Em localhost (`DJANGO_DEBUG=1`), `simular_mercado` gera e substitui todo o dado de mercado por dados fictícios, e `ingerir_bcb` recusa a execução. Dados reais só entram com `DJANGO_DEBUG=0`, e isso ainda não foi implementado para a CVM e o Tesouro.

## Testes

```bash
python manage.py test contas mercado
```

## Endpoints

| Método | Rota | Acesso |
|---|---|---|
| GET | `/api/contas/csrf/` | público (entrega o cookie CSRF) |
| POST | `/api/contas/cadastro/` | público, 10/hora |
| POST | `/api/contas/confirmar-email/` | público |
| POST | `/api/contas/login/` | público, 5/minuto |
| POST | `/api/contas/logout/` | logado, com `X-CSRFToken` |
| GET | `/api/contas/me/` | logado |
| POST | `/api/contas/recuperar-senha/` | público, 5/hora |
| POST | `/api/contas/redefinir-senha/` | público |
| GET | `/api/mercado/ativos/?tipo=&busca=` | público |
| GET | `/api/mercado/ativos/<codigo>/` | público |
| GET | `/api/mercado/ativos/<codigo>/indicadores/` | logado (RN19) |
| GET | `/api/mercado/macro/` | público |
| GET | `/api/mercado/tesouro/` | público |
