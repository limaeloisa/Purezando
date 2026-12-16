import os
import unittest

os.environ["DB_DRIVER"] = "sqlite"
os.environ["DB_PATH"] = ":memory:"

from app import app, db
from app.models.categoria import Categoria
from app.models.pergunta import Pergunta
from app.models.usuario import Usuario


class AppTestCase(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        self.context = app.app_context()
        self.context.push()
        db.drop_all()
        db.create_all()
        self.client = app.test_client()

    def tearDown(self):
        db.session.remove()
        self.context.pop()

    def criar_categoria(self, nome="História", descricao="Descrição local"):
        categoria = Categoria(nome=nome, descricao=descricao)
        db.session.add(categoria)
        db.session.commit()
        return categoria

    def criar_pergunta(self, categoria, enunciado="Qual é a capital?"):
        pergunta = Pergunta(
            enunciado=enunciado,
            categoria_id=categoria.id,
            opcao_a="A",
            opcao_b="B",
            opcao_c="C",
            opcao_d="D",
            resposta_correta="A",
            pontos=100,
            dificuldade="muito_facil",
        )
        db.session.add(pergunta)
        db.session.commit()
        return pergunta

    def criar_usuario(self, nome_usuario="usuario", tipo_usuario="jogador", senha="hash"):
        usuario = Usuario(
            nome="Usuário",
            nome_usuario=nome_usuario,
            senha=senha,
            tipo_usuario=tipo_usuario,
        )
        db.session.add(usuario)
        db.session.commit()
        return usuario

    def autenticar(self, usuario):
        with self.client.session_transaction() as sessao:
            sessao["usuario_id"] = usuario.id
            sessao["tipo_usuario"] = usuario.tipo_usuario
