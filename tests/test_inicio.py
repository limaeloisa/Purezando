from base import AppTestCase


class InicioTests(AppTestCase):
    def test_inicio_retorna_pagina_inicial(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_sobre_retorna_pagina_informativa(self):
        response = self.client.get("/sobre")
        self.assertEqual(response.status_code, 200)
