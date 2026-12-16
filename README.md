# Purezando

Aplicação web de quizzes sobre a história, a cultura e a geografia de Pureza/RN. Jogadores podem responder quizzes e consultar resultados, rankings e histórico; administradores gerenciam usuários, categorias e perguntas.

## Demonstração visual

Não há um script de demonstração automatizada com Chromium neste repositório. Para abrir a aplicação no navegador, configure e inicie o servidor local.

Na raiz do projeto, crie o ambiente virtual e instale as dependências:

```cmd
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para executar localmente com SQLite, selecione o banco e inicialize as tabelas:

```powershell
$env:DB_DRIVER = "sqlite"
$env:DB_PATH = "instance/purezando.sqlite3"
.\.venv\Scripts\python.exe -m flask --app app init-db
```

Inicie o servidor:

```powershell
.\.venv\Scripts\python.exe -m flask --app app run
```

Abra <http://127.0.0.1:5000> no navegador. A aplicação usa o banco SQLite local em `instance/purezando.sqlite3`; não é um banco temporário.

### Usar Supabase

Configure as variáveis no ambiente ou no arquivo local `config.env` (não o adicione ao Git). A aplicação aceita uma URL PostgreSQL completa em `DATABASE_URL` ou as variáveis abaixo:

```env
DB_DRIVER=postgresql
user=postgres
password=sua-senha-do-banco
host=seu-host-do-pooler.supabase.com
port=6543
dbname=postgres
DB_SSLMODE=require
```

Use as credenciais de conexão PostgreSQL exibidas em **Supabase → Connect**. `SUPABASE_URL` e a chave de API, sozinhas, não substituem a URL ou as credenciais do banco.

## Testes

Para executar os testes automatizados:

```cmd
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Os testes cobrem a configuração da URL PostgreSQL, validação de perguntas, quizzes, administração e ranking. Eles usam SQLite em memória e não fazem conexão com Supabase, MySQL, serviços externos ou hardware.

## Documentação detalhada

A documentação completa do projeto, incluindo arquitetura, código, modelos, rotas,
fluxos de usuário, configuração de banco e explicação da suíte de testes, está em
[DOCUMENTACAO_PROJETO.txt](DOCUMENTACAO_PROJETO.txt).


