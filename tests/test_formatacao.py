from datetime import datetime

from app.routes import formatar_data_historico
from base import AppTestCase


class FormatacaoTests(AppTestCase):
    def test_formatar_data_historico_fuso_brasilia(self):
        texto = formatar_data_historico(datetime(2026, 1, 2, 15, 30))
        self.assertEqual(texto, "02/01/2026 12:30")
