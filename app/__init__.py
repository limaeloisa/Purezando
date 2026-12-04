from pathlib import Path

import click
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from supabase import Client, create_client
from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError

from config import Config, parse_postgresql_url, supabase_key, supabase_url

BASE_DIR = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static")
)
app.config.from_object(Config)

supabase_client: Client | None = None
if supabase_url and supabase_key:
	supabase_client = create_client(supabase_url, supabase_key)
	app.extensions["supabase"] = supabase_client

db = SQLAlchemy(app)


@app.cli.command("test-db-connection")
def test_database_connection():
	try:
		with db.engine.connect() as connection:
			connection.execute(text("SELECT 1"))
	except SQLAlchemyError as error:
		app.logger.exception("Falha ao testar conexão com o banco")
		raise click.ClickException(
			"Não foi possível conectar. Confira DATABASE_URL e as configurações "
			"de rede do Supabase."
		) from error
	click.echo("Conexão com o banco estabelecida.")


try:
    import routes 
except ImportError:  
    from . import routes  


def migrate_database_schema():
	from app.models.categoria import Categoria
	from app.models.pergunta import Pergunta
	from app.models.resultado_quiz import ResultadoQuiz

	db.create_all()
	columnas_pergunta = {
		columna["name"]
		for columna in inspect(db.engine).get_columns(Pergunta.__tablename__)
	}
	if "pontos" not in columnas_pergunta:
		with db.engine.begin() as conexao:
			conexao.execute(text(
				"ALTER TABLE perguntas ADD COLUMN pontos "
				"INTEGER NOT NULL DEFAULT 100"
			))
	if "dificuldade" not in columnas_pergunta:
		with db.engine.begin() as conexao:
			conexao.execute(text(
				"ALTER TABLE perguntas ADD COLUMN dificuldade "
				"VARCHAR(20) NOT NULL DEFAULT 'muito_facil'"
			))
		with db.engine.begin() as conexao:
			conexao.execute(text(
				"UPDATE perguntas SET dificuldade = CASE "
				"WHEN pontos <= 100 THEN 'muito_facil' "
				"WHEN pontos <= 200 THEN 'facil' "
				"WHEN pontos <= 300 THEN 'media' "
				"WHEN pontos <= 400 THEN 'dificil' "
				"WHEN pontos <= 500 THEN 'muito_dificil' "
				"WHEN pontos <= 600 THEN 'desafio' "
				"WHEN pontos <= 700 THEN 'especial' "
				"WHEN pontos <= 800 THEN 'avancado' "
				"WHEN pontos <= 900 THEN 'especialista' "
				"WHEN pontos <= 1000 THEN 'mestre' "
				"WHEN pontos <= 1100 THEN 'lendario' "
				"ELSE 'supremo' END"
			))
	with db.engine.begin() as conexao:
		conexao.execute(text(
			"UPDATE perguntas SET pontos = CASE dificuldade "
			"WHEN 'muito_facil' THEN 100 "
			"WHEN 'facil' THEN 200 "
			"WHEN 'media' THEN 300 "
			"WHEN 'dificil' THEN 400 "
			"WHEN 'muito_dificil' THEN 500 "
			"WHEN 'desafio' THEN 600 "
			"WHEN 'especial' THEN 700 "
			"WHEN 'avancado' THEN 800 "
			"WHEN 'especialista' THEN 900 "
			"WHEN 'mestre' THEN 1000 "
			"WHEN 'lendario' THEN 1100 "
			"WHEN 'supremo' THEN 1200 "
			"ELSE pontos END"
		))

	columnas_resultado = {
		columna["name"]
		for columna in inspect(db.engine).get_columns(ResultadoQuiz.__tablename__)
	}
	with db.engine.begin() as conexao:
		if "pontuacao_maxima" not in columnas_resultado:
			conexao.execute(text(
				"ALTER TABLE resultado_quiz ADD COLUMN pontuacao_maxima "
				"INTEGER NOT NULL DEFAULT 0"
			))
		if "acertos" not in columnas_resultado:
			conexao.execute(text(
				"ALTER TABLE resultado_quiz ADD COLUMN acertos "
				"INTEGER NOT NULL DEFAULT 0"
			))
		conexao.execute(text(
			"UPDATE resultado_quiz "
			"SET pontuacao_maxima = total_perguntas "
			"WHERE pontuacao_maxima = 0"
		))
		conexao.execute(text(
			"UPDATE resultado_quiz SET acertos = pontuacao WHERE acertos = 0"
		))


@app.cli.command("init-db")
def initialize_database():
	from app.models.categoria import Categoria
	from app.models.pergunta import Pergunta

	migrate_database_schema()

	conteudo_inicial = [
		(
			"História",
			"Memórias, origens e acontecimentos de Pureza/RN.",
			[
				("O que uma fonte histórica pode revelar?", ["A previsão do tempo de amanhã", "Como as pessoas viviam em outra época", "A velocidade da internet", "A distância até a Lua"], "B"),
				("Qual destes itens pode ser uma fonte histórica?", ["Uma senha de Wi-Fi", "Um documento antigo", "Um sinal de trânsito novo", "Uma previsão do tempo"], "B"),
				("Como a memória de uma comunidade pode ser preservada?", ["Somente mapas de outros países", "Apenas notícias sobre esportes", "Relatos de moradores e registros locais", "Somente fotografias sem contexto"], "C")
			]
		),
		(
			"Cultura",
			"Tradições, costumes e expressões culturais locais.",
			[
				("Qual opção representa uma expressão cultural?", ["A senha de uma conta", "A velocidade de um automóvel", "Festas, músicas e tradições", "A previsão de chuva"], "C"),
				("A cultura de uma comunidade é formada por...", ["Somente prédios novos", "Costumes, saberes e modos de vida", "Apenas regras de trânsito", "Somente produtos importados"], "B"),
				("Uma tradição pode ser transmitida...", ["Somente por máquinas", "Apenas por placas de trânsito", "Sem participação das pessoas", "Entre diferentes gerações"], "D")
			]
		),
		(
			"Geografia",
			"Localização, território e características de Pureza/RN.",
			[
				("Pureza fica em qual estado brasileiro?", ["Paraíba", "Ceará", "Rio Grande do Norte", "Pernambuco"], "C"),
				("Em qual região do Brasil está o Rio Grande do Norte?", ["Norte", "Nordeste", "Centro-Oeste", "Sul"], "B"),
				("Qual é a capital do Rio Grande do Norte?", ["Mossoró", "Parnamirim", "Caicó", "Natal"], "D")
			]
		)
	]
	for nome, descricao, questoes in conteudo_inicial:
		categoria = Categoria.query.filter_by(nome=nome).first()
		if categoria is None:
			categoria = Categoria(nome=nome, descricao=descricao)
			db.session.add(categoria)
			db.session.flush()
		if not categoria.perguntas:
			for enunciado, opcoes, correta in questoes:
				db.session.add(Pergunta(
					enunciado=enunciado,
					categoria_id=categoria.id,
					opcao_a=opcoes[0],
					opcao_b=opcoes[1],
					opcao_c=opcoes[2],
					opcao_d=opcoes[3],
					resposta_correta=correta
				))
	db.session.commit()
	print("Tabelas criadas ou atualizadas.")


@app.cli.command("promover-admin")
@click.argument("nome_usuario")
def promover_admin(nome_usuario):
	from app.models.usuario import Usuario

	usuario = Usuario.query.filter_by(nome_usuario=nome_usuario).first()
	if usuario is None:
		raise click.ClickException("Usuário não encontrado.")

	usuario.tipo_usuario = "admin"
	db.session.commit()
	print(f"{nome_usuario} agora tem perfil de administrador.")


@app.cli.command("redefinir-senha-admin")
@click.argument("nome_usuario")
def redefinir_senha_admin(nome_usuario):
	from werkzeug.security import generate_password_hash

	from app.models.usuario import Usuario

	usuario = Usuario.query.filter_by(nome_usuario=nome_usuario).first()
	if usuario is None or (usuario.tipo_usuario or "").strip().lower() != "admin":
		raise click.ClickException("Conta de administrador não encontrada.")

	senha = click.prompt(
		"Nova senha",
		hide_input=True,
		confirmation_prompt=True
	)
	if len(senha) < 8:
		raise click.ClickException("A senha deve ter pelo menos 8 caracteres.")

	try:
		usuario.senha = generate_password_hash(senha)
		db.session.commit()
	except SQLAlchemyError:
		db.session.rollback()
		raise

	print("Senha do administrador redefinida.")
