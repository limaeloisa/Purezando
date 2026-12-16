import os
from unittest.mock import patch

from base import AppTestCase
from config import Config


class ConfiguracaoTests(AppTestCase):
    def test_sqlite_gera_url_da_configuracao(self):
        with patch.dict(os.environ, {"DB_DRIVER": "sqlite", "DB_PATH": ":memory:"}, clear=True):
            uri = Config.get_uri()
        self.assertEqual(uri.drivername, "sqlite")
        self.assertEqual(uri.database, ":memory:")
