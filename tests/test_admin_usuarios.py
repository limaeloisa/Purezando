from app import db
from app.models.usuario import Usuario
from base import AppTestCase


class AdminUsuariosTests(AppTestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.criar_usuario("admin", "admin")
        self.autenticar(self.admin)

    def test_admin_cria_usuario(self):
        response = self.client.post("/admin/usuarios", data={
            "nome": "João",
            "nome_usuario": "joao",
            "senha": "senha123",
            "tipo_usuario": "jogador",
        })
        self.assertEqual(response.status_code, 302)
        self.assertIsNotNone(Usuario.query.filter_by(nome_usuario="joao").first())

    def test_admin_exclui_usuario(self):
        usuario = self.criar_usuario("joao")
        response = self.client.post(f"/admin/usuarios/{usuario.id}/excluir")
        self.assertEqual(response.status_code, 302)
        self.assertIsNone(db.session.get(Usuario, usuario.id))
