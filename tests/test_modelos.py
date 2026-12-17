from base import AppTestCase
from sqlalchemy import inspect, text

from app import db, migrate_database_schema


class ModelosTests(AppTestCase):
    def test_pergunta_expõe_quatro_opcoes(self):
        categoria = self.criar_categoria()
        pergunta = self.criar_pergunta(categoria)
        self.assertEqual(pergunta.opcoes, ["A", "B", "C", "D"])

    def test_categoria_pode_manter_perguntas(self):
        categoria = self.criar_categoria()
        self.criar_pergunta(categoria)
        self.assertEqual(len(categoria.perguntas), 1)

    def test_migracao_adiciona_colunas_em_tabela_pergunta_existente(self):
        categoria = self.criar_categoria()
        db.session.execute(text("DROP TABLE pergunta"))
        db.session.execute(text(
            "CREATE TABLE pergunta ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "enunciado TEXT NOT NULL, "
            "categoria_id INTEGER NOT NULL, "
            "opcao_a VARCHAR(255) NOT NULL, "
            "opcao_b VARCHAR(255) NOT NULL, "
            "opcao_c VARCHAR(255) NOT NULL, "
            "opcao_d VARCHAR(255) NOT NULL, "
            "resposta_correta VARCHAR(1) NOT NULL)"
        ))
        db.session.execute(text(
            "INSERT INTO pergunta (enunciado, categoria_id, opcao_a, opcao_b, "
            "opcao_c, opcao_d, resposta_correta) "
            "VALUES ('Pergunta antiga', :categoria_id, 'A', 'B', 'C', 'D', 'A')"
        ), {"categoria_id": categoria.id})
        db.session.commit()

        migrate_database_schema()

        colunas = {
            coluna["name"]
            for coluna in inspect(db.engine).get_columns("pergunta")
        }
        self.assertIn("pontos", colunas)
        self.assertIn("dificuldade", colunas)
        pergunta = db.session.execute(text(
            "SELECT pontos, dificuldade FROM pergunta"
        )).one()
        self.assertEqual(pergunta.pontos, 100)
        self.assertEqual(pergunta.dificuldade, "muito_facil")
