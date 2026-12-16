from werkzeug.security import generate_password_hash

from base import AppTestCase


class LoginTests(AppTestCase):
    def test_login_rejeita_senha_invalida(self):
        self.criar_usuario("maria", "jogador", generate_password_hash("senha123"))
        response = self.client.post("/login", data={
            "nome_usuario": "maria",
            "senha": "errada",
        })
        self.assertIn(b"Usu", response.data)

    def test_login_de_jogador_redireciona_para_categorias(self):
        self.criar_usuario("maria", "jogador", generate_password_hash("senha123"))
        response = self.client.post("/login", data={
            "nome_usuario": "maria",
            "senha": "senha123",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/categorias")
