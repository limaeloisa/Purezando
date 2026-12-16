from base import AppTestCase


class LogoutTests(AppTestCase):
    def test_logout_limpa_sessao(self):
        usuario = self.criar_usuario("maria")
        self.autenticar(usuario)
        response = self.client.post("/logout")
        self.assertEqual(response.status_code, 302)
        with self.client.session_transaction() as sessao:
            self.assertNotIn("usuario_id", sessao)
