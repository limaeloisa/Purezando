from base import AppTestCase


class CadastroTests(AppTestCase):
    def test_cadastro_rejeita_senha_curta(self):
        response = self.client.post("/cadastro", data={
            "nome": "Maria",
            "nome_usuario": "maria",
            "senha": "123",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"pelo menos 8 caracteres", response.data)

    def test_cadastro_cria_jogador(self):
        response = self.client.post("/cadastro", data={
            "nome": "Maria",
            "nome_usuario": "maria",
            "senha": "senha-segura",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/login")
