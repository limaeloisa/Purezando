from base import AppTestCase


class QuizValidacaoTests(AppTestCase):
    def test_quiz_exige_todas_as_respostas(self):
        usuario = self.criar_usuario("maria")
        categoria = self.criar_categoria()
        self.criar_pergunta(categoria)
        self.autenticar(usuario)
        response = self.client.post("/quiz", data={"categoria": str(categoria.id)})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Responda todas", response.data)

    def test_quiz_rejeita_categoria_invalida(self):
        usuario = self.criar_usuario("maria")
        self.autenticar(usuario)
        response = self.client.post("/quiz", data={"categoria": "invalida"})
        self.assertEqual(response.status_code, 302)
