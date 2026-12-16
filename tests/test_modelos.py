from base import AppTestCase


class ModelosTests(AppTestCase):
    def test_pergunta_expõe_quatro_opcoes(self):
        categoria = self.criar_categoria()
        pergunta = self.criar_pergunta(categoria)
        self.assertEqual(pergunta.opcoes, ["A", "B", "C", "D"])

    def test_categoria_pode_manter_perguntas(self):
        categoria = self.criar_categoria()
        self.criar_pergunta(categoria)
        self.assertEqual(len(categoria.perguntas), 1)
