from base import AppTestCase


class AdminAcessoTests(AppTestCase):
    def test_jogador_nao_acessa_painel_admin(self):
        usuario = self.criar_usuario("maria")
        self.autenticar(usuario)
        response = self.client.get("/admin")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/categorias")

    def test_admin_acessa_painel(self):
        admin = self.criar_usuario("admin", "admin")
        self.autenticar(admin)
        response = self.client.get("/admin")
        self.assertEqual(response.status_code, 200)
