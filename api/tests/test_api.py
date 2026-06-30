import json
import unittest
from io import BytesIO

from api.app import CoworkingHandler


RESERVA_FIELDS = {
    "id",
    "cliente",
    "empresa",
    "sala",
    "data",
    "hora_inicio",
    "hora_fim",
    "quantidade_pessoas",
    "status",
    "plano",
    "valor_total",
    "observacoes",
}


class OutputBuffer(BytesIO):
    def close(self):
        pass


class FakeSocket:
    def __init__(self, request):
        self.input = BytesIO(request)
        self.output = OutputBuffer()

    def makefile(self, mode, *args, **kwargs):
        if "r" in mode:
            return self.input
        return self.output

    def sendall(self, data):
        self.output.write(data)


class CoworkingApiTestCase(unittest.TestCase):
    def request_json(self, path):
        request = (
            f"GET {path} HTTP/1.1\r\n"
            "Host: localhost\r\n"
            "Connection: close\r\n"
            "\r\n"
        ).encode("ascii")
        socket = FakeSocket(request)

        CoworkingHandler(socket, ("127.0.0.1", 12345), None)

        response = socket.output.getvalue()
        header, body = response.split(b"\r\n\r\n", 1)
        status_line = header.splitlines()[0].decode("ascii")
        status = int(status_line.split()[1])

        return status, json.loads(body.decode("utf-8"))

    def test_lista_reservas_retorna_http_200(self):
        status, payload = self.request_json("/reservas")

        self.assertEqual(status, 200)
        self.assertTrue(payload["success"])
        self.assertIn("items", payload["data"])

    def test_lista_reservas_tem_estrutura_json_padronizada(self):
        status, payload = self.request_json("/reservas")

        self.assertEqual(status, 200)
        self.assertIn("success", payload)
        self.assertIn("message", payload)
        self.assertIn("data", payload)
        self.assertIn("total", payload["data"])
        self.assertIn("items", payload["data"])

    def test_reserva_possui_campos_obrigatorios(self):
        status, payload = self.request_json("/reservas")

        self.assertEqual(status, 200)
        primeira_reserva = payload["data"]["items"][0]
        self.assertEqual(RESERVA_FIELDS, set(primeira_reserva.keys()))

    def test_reserva_inexistente_retorna_404(self):
        status, payload = self.request_json("/reservas/999")

        self.assertEqual(status, 404)
        self.assertFalse(payload["success"])
        self.assertIsNone(payload["data"])
        self.assertEqual(payload["message"], "Reserva nao encontrada")

    def test_status_retorna_saude_da_aplicacao(self):
        status, payload = self.request_json("/status")

        self.assertEqual(status, 200)
        self.assertTrue(payload["success"])
        self.assertEqual(payload["data"]["nome"], "Coworking Manager API")
        self.assertEqual(payload["data"]["versao"], "1.0.0")
        self.assertEqual(payload["data"]["status"], "online")

    def test_lista_reservas_tem_no_minimo_dez_registros(self):
        status, payload = self.request_json("/reservas")

        self.assertEqual(status, 200)
        self.assertGreaterEqual(payload["data"]["total"], 10)


if __name__ == "__main__":
    unittest.main()
