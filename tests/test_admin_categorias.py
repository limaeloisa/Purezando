from app import db
from app.models.categoria import Categoria
from base import AppTestCase


class AdminCategoriasTests(AppTestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.criar_usuario("admin", "admin")
        self.autenticar(self.admin)

    def test_admin_cria_categoria(self):
        response = self.client.post("/admin/categorias", data={
            "nome": "Arte",
            "descricao": "Expressões culturais",
        })
        self.assertEqual(response.status_code, 302)
        self.assertIsNotNone(Categoria.query.filter_by(nome="Arte").first())

    def test_admin_edita_categoria(self):
        categoria = self.criar_categoria("Arte", "Descrição antiga")
        response = self.client.post(
            f"/admin/categorias/{categoria.id}/editar",
            data={"nome": "Artes", "descricao": "Descrição nova"},
        )
        self.assertEqual(response.status_code, 302)
        db.session.refresh(categoria)
        self.assertEqual(categoria.nome, "Artes")
