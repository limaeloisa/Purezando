from app import db
from app.models.pergunta import Pergunta
from base import AppTestCase


class AdminPerguntasTests(AppTestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.criar_usuario("admin", "admin")
        self.autenticar(self.admin)

    def test_admin_cria_pergunta_com_dificuldade(self):
        categoria = self.criar_categoria()
        response = self.client.post("/admin/perguntas", data={
            "enunciado": "Nova pergunta?",
            "categoria_id": str(categoria.id),
            "opcao_a": "A",
            "opcao_b": "B",
            "opcao_c": "C",
            "opcao_d": "D",
            "resposta_correta": "C",
            "dificuldade": "media",
        })
        self.assertEqual(response.status_code, 302)
        pergunta = Pergunta.query.filter_by(enunciado="Nova pergunta?").first()
        self.assertIsNotNone(pergunta)
        self.assertEqual(pergunta.pontos, 300)

    def test_admin_exclui_pergunta(self):
        categoria = self.criar_categoria()
        pergunta = self.criar_pergunta(categoria)
        response = self.client.post(f"/admin/perguntas/{pergunta.id}/excluir")
        self.assertEqual(response.status_code, 302)
        self.assertIsNone(db.session.get(Pergunta, pergunta.id))
