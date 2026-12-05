"""Comprueba los tres escenarios con los servicios de Docker Compose activos."""
import json
import time
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen


def pedido(numero, caso):
    url = f"http://127.0.0.1:8000/pedidos/{numero}?caso={caso}"
    try:
        with urlopen(url, timeout=10) as respuesta:
            return respuesta.status, json.load(respuesta)
    except HTTPError as error:
        return error.code, json.load(error)


class PracticaTest(unittest.TestCase):
    def test_pago_exitoso(self):
        estado, datos = pedido("101", "normal")
        self.assertEqual(estado, 200)
        self.assertEqual(datos["estado"], "aprobado")
        self.assertEqual(datos["pedido_id"], "101")

    def test_pago_lento(self):
        inicio = time.monotonic()
        estado, datos = pedido("102", "lento")
        self.assertEqual(estado, 200)
        self.assertEqual(datos["estado"], "aprobado")
        self.assertGreaterEqual(time.monotonic() - inicio, 2)

    def test_error_de_pago(self):
        estado, datos = pedido("103", "error")
        self.assertEqual(estado, 502)
        self.assertEqual(datos["pedido_id"], "103")
        self.assertEqual(datos["estado"], "error")


if __name__ == "__main__":
    unittest.main()
