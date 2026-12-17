# Purezando

Purezando é uma aplicação web de quizzes educativos sobre Pureza/RN. Jogadores criam uma conta, escolhem categorias, respondem perguntas com pontuação por dificuldade e acompanham resultados no histórico e no ranking. Administradores gerenciam usuários, categorias e perguntas e podem testar quizzes sem registrar partidas.

## Requisitos

- Python 3.12 ou superior
- Windows PowerShell (os comandos abaixo usam o ambiente virtual `.venv`)

## Instalação

Na raiz do projeto, crie e ative o ambiente virtual e instale as dependências da aplicação:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para desenvolver e executar os testes E2E, instale também as dependências de desenvolvimento e o navegador Chromium do Playwright:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.dev.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

`requirements.txt` contém dependências da aplicação. `requirements.dev.txt` inclui essas dependências e as ferramentas de teste Playwright/pytest.

## Configuração do banco

A aplicação suporta SQLite para desenvolvimento local e PostgreSQL (incluindo Supabase) ou MySQL através de variáveis de ambiente. Não coloque senhas ou URLs com credenciais no Git.

### SQLite local

No PowerShell, selecione SQLite e o caminho do arquivo:

```powershell
$env:DB_DRIVER = "sqlite"
$env:DB_PATH = "instance/purezando.sqlite3"
```

### PostgreSQL / Supabase

Configure uma URL PostgreSQL completa em `DATABASE_URL` ou use os campos individuais. Exemplo para `config.env` (arquivo local, não versionado):

```env
DATABASE_URL=postgresql://USUARIO:SENHA@HOST:6543/postgres
DB_SSLMODE=require
```

Use a URL do **Transaction pooler** exibida em Supabase → Connect. `SUPABASE_URL` e a chave da API não substituem a URL de conexão do PostgreSQL.

Também é possível configurar `DB_DRIVER=postgresql`, `user`, `password`, `host`, `port` e `dbname`.

### MySQL

Configure `DB_DRIVER=mysql`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` e `DB_NAME`.

## Inicialização e execução

Com o banco configurado, crie ou atualize as tabelas e carregue o conteúdo inicial:

```powershell
.\.venv\Scripts\python.exe -m flask --app app init-db
```

Inicie o servidor local:

```powershell
.\.venv\Scripts\python.exe -m flask --app app run
```

Acesse <http://127.0.0.1:5000>.

## Testes

Os testes unitários usam SQLite em memória:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Os 16 testes E2E usam Playwright e Chromium:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/e2e -v
```

A suíte E2E cria seus próprios usuários e dados em SQLite em memória; não acessa o banco configurado para a aplicação nem o banco de produção.

### Usuários de teste E2E

| Perfil | Usuário | Senha |
| --- | --- | --- |
| Administrador de teste | `admin_teste` | `senha-de-admin` |
| Jogador de teste | `jogador_teste` | `senha-de-teste` |

Essas contas só existem durante os testes Playwright, são recriadas pela fixture em `tests/e2e/conftest.py` e não devem ser usadas em produção.
