# PUREZANDO QUIZZ

Quiz educativo sobre Pureza/RN, com áreas de jogador e administrador.

## Organização

```text
app/
	forms/                 formulários compartilhados
	models/                modelos SQLAlchemy compartilhados
	templates/
		public/              telas de jogador e páginas públicas
		private/             dashboard e telas administrativas
	static/
		public/              CSS, JS e imagens públicas
		private/             CSS e JS do dashboard
routes.py                rotas públicas e administrativas
```

A pasta `private` organiza os arquivos administrativos; a proteção efetiva é feita
pelos controles de perfil nas rotas Flask. Não coloque senhas ou outros segredos em
arquivos estáticos.

## Executar localmente

1. Instale as dependências: `pip install -r requirements.txt`.
2. Sem configuração de banco remoto, a aplicação usa o SQLite local em
   `instance/purezando.sqlite3`. Para escolher outro caminho ou definir uma chave
   de sessão persistente, adicione ao `config.env`:

	```env
	DB_DRIVER=sqlite
	DB_PATH=instance/purezando.sqlite3
	SECRET_KEY=gere-uma-chave-segura
	```

3. Crie/atualize as tabelas e os dados de exemplo: `python -m flask --app app init-db`.
4. Inicie o servidor com `python -m flask --app app run --debug` e abra
   `http://127.0.0.1:5000`.

O comando `init-db` cria as tabelas e inclui três categorias com perguntas de
exemplo na primeira inicialização. No painel `/admin`, é possível criar, editar
e excluir usuários, categorias e perguntas. A senha é armazenada com hash.

Cada pergunta tem enunciado, categoria, quatro alternativas, a alternativa
correta e um nível de dificuldade escolhido no painel administrativo. A
dificuldade define automaticamente a pontuação, de 100 a 1200 pontos em
incrementos de 100: muito fácil, fácil, média, difícil, muito difícil, desafio,
especial, avançado, especialista, mestre, lendário e supremo. Só respostas
corretas somam pontos. O resultado, a média por questão, o aproveitamento, o
histórico e o ranking usam os pontos definidos para cada pergunta.

Ao atualizar uma instalação existente, execute
`python -m flask --app app init-db` para adicionar os campos ausentes de
pontuação e dificuldade. A migração é executada explicitamente para que a
indisponibilidade temporária do banco não impeça a página inicial de abrir.
As perguntas já cadastradas recebem uma
dificuldade correspondente à pontuação anterior: até 100 pontos vira muito
fácil; até 200, fácil; até 300, média; até 400, difícil; até 500, muito difícil;
até 600, desafio; até 700, especial; até 800, avançado; até 900, especialista;
até 1000, mestre; até 1100, lendário; acima disso, supremo. Resultados antigos
mantêm a pontuação e os acertos que tinham antes da atualização.

## Supabase (PostgreSQL)

O app usa SQLAlchemy para os dados do quiz. O pacote `supabase` também está
instalado e o cliente fica disponível em `app.supabase_client` para integrações
com a API Supabase. A chave publishable configura esse cliente, mas não substitui
a senha/conexão PostgreSQL que o SQLAlchemy precisa para acessar as tabelas.
`SUPABASE_URL` e `SUPABASE_PUBLISHABLE_KEY` devem ser configuradas juntas.

No Supabase, copie a connection string em **Connect → Transaction pooler** e
configure as variáveis na raiz do projeto em `.env`:

```env
DATABASE_URL=postgresql://postgres.PROJECT_REF:SENHA@HOST_DO_POOLER:6543/postgres
SUPABASE_URL=https://PROJECT_REF.supabase.co
SUPABASE_PUBLISHABLE_KEY=sb_publishable_sua_chave
SECRET_KEY=uma_chave_longa_e_aleatoria
```

Use os valores exatos mostrados pelo painel. A connection string precisa incluir
a senha do banco; a chave publishable não serve como senha. O app exige
`DATABASE_URL` para não iniciar silenciosamente usando SQLite quando as variáveis
do projeto Supabase estão presentes. A conexão PostgreSQL usa SSL (`sslmode=require`)
por padrão. Não versione `.env`, senhas ou chaves.

Instale as dependências com `pip install -r requirements.txt` e teste primeiro
a conexão, sem criar ou alterar tabelas:

```powershell
python -m flask --app app test-db-connection
```

Esse comando executa somente `SELECT 1`. Não executa `db.create_all()` nem apaga
dados. Só depois de confirmar a conexão e decidir como provisionar o esquema,
use o comando administrativo `init-db`, que cria/atualiza tabelas e pode inserir
categorias e perguntas de exemplo; ele não copia registros do Aiven.

### Publicar na Vercel

O repositório já contém `vercel.json` e `requirements.producao.txt`. Importe o
repositório na Vercel e configure, em **Project Settings → Environment
Variables**, as mesmas variáveis PostgreSQL e `SECRET_KEY` do `.env` para os
ambientes Production e Preview. Use os valores do **Transaction pooler** do
Supabase e não inclua os nomes das variáveis nem aspas no campo de valor. Faça
o deploy e teste as rotas públicas, cadastro, login e gravação/leitura de dados.

As variáveis devem ser cadastradas diretamente nos painéis do Supabase e da
Vercel. Gere uma chave Flask independente da senha do banco; por exemplo,
`python -c "import secrets; print(secrets.token_hex(32))"`.

### MySQL legado

Para manter uma instalação MySQL existente, configure `DB_DRIVER=mysql` e
`DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` e `DB_NAME` no `config.env`.
Quando as configurações MySQL estiverem presentes, o aplicativo também seleciona
MySQL automaticamente se nenhum driver PostgreSQL ou MySQL for definido. Se o
servidor exigir um certificado CA, informe seu caminho em `DB_SSL_CA`.

## Primeiro administrador

O cadastro público sempre cria uma conta de jogador. Para promover uma conta
existente usando o ORM SQLAlchemy:

```powershell
python -m flask --app app promover-admin seu_usuario
```

Entre em `/admin/login`. A partir do painel, administradores podem alterar o perfil
das outras contas, editar nomes de usuário e redefinir senhas. Jogadores e
administradores têm rotas e navegação separadas.

Se não conseguir entrar, redefina a senha no ambiente conectado ao banco correto.
O comando solicita a nova senha sem exibi-la e grava somente o hash:

```powershell
python -m flask --app app redefinir-senha-admin seu_usuario
```

Use esse comando somente depois de confirmar que `.env` ou `config.env` aponta
para o banco que deseja atualizar. A conta precisa já ter o perfil de administrador.

## Usuários de teste

- Administrador: os usuários existentes no Aiven não são copiados para o
	Supabase. Cadastre uma conta em `/cadastro` e promova-a com o comando
	`promover-admin` após conectar ao banco Supabase.
- Jogador: cadastre uma conta de teste em `/cadastro` e use a senha escolhida no
	formulário para validar login, quiz, resultado e histórico.
- Para testar localmente sem afetar o banco remoto, configure SQLite conforme a seção de
	execução e crie os usuários de teste pelo próprio cadastro.

O esquema é criado por `init-db`, mas a migração de dados e contas do Aiven precisa
ser feita separadamente caso esses registros devam ser preservados. Não versione
`.env`, `config.env`, senhas ou hashes; os arquivos estão cobertos pelo `.gitignore`.