from app import db
from base import AppTestCase


class CategoriasTests(AppTestCase):
    def test_categorias_lista_no_ambiente_logado(self):
        usuario = self.criar_usuario("maria")
        self.criar_categoria("Cultura")
        self.autenticar(usuario)
        response = self.client.get("/categorias")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Cultura", response.data)

    def test_quiz_rejeita_categoria_sem_perguntas(self):
        usuario = self.criar_usuario("maria")
        categoria = self.criar_categoria("Geografia")
        self.autenticar(usuario)
        response = self.client.post("/quiz", data={"categoria": str(categoria.id)})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/categorias")
