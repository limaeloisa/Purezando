from base import AppTestCase


class PerfilTests(AppTestCase):
    def test_pagina_requer_autenticacao(self):
        response = self.client.get("/categorias")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

    def test_jogador_acessa_categorias(self):
        usuario = self.criar_usuario("maria")
        self.autenticar(usuario)
        response = self.client.get("/categorias")
        self.assertEqual(response.status_code, 200)
