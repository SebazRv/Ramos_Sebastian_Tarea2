import json
import os
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
from unittest.mock import patch

from app.main import Manejador, estado_por_tiempo, mantenimiento_habilitado


class PruebasLogica(unittest.TestCase):
    def test_respuesta_rapida(self):
        self.assertEqual(estado_por_tiempo(200), "saludable")

    def test_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(500), "saludable")

    def test_respuesta_lenta(self):
        self.assertEqual(estado_por_tiempo(750), "revisar")

    def test_rechaza_tiempo_negativo(self):
        with self.assertRaises(ValueError):
            estado_por_tiempo(-1)

    def test_mantenimiento_true(self):
        self.assertTrue(mantenimiento_habilitado("true"))

    def test_mantenimiento_false(self):
        self.assertFalse(mantenimiento_habilitado("false"))

    def test_mantenimiento_no_configurado(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(mantenimiento_habilitado())


class PruebasEndpointSalud(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Manejador)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def consultar(self):
        try:
            response = urlopen(self.url + "/salud", timeout=3)
            return response.status, json.loads(response.read())
        except HTTPError as error:
            return error.code, json.loads(error.read())

    def test_salud_activa_responde_200(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "false"}):
            status, body = self.consultar()
        self.assertEqual(status, 200)
        self.assertEqual(body["estado"], "activo")

    def test_salud_mantenimiento_responde_503(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "true"}):
            status, body = self.consultar()
        self.assertEqual(status, 503)
        self.assertEqual(body["estado"], "mantenimiento")


if __name__ == "__main__":
    unittest.main()
