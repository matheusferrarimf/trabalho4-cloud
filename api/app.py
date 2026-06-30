import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse


APP_NAME = "Coworking Manager API"
APP_VERSION = "1.0.0"
DATA_FILE = Path(__file__).resolve().parent / "data" / "reservas.json"


def load_reservas(data_file=DATA_FILE):
    with data_file.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_response(success, message, data=None, error=None):
    payload = {
        "success": success,
        "message": message,
        "data": data,
    }

    if error:
        payload["error"] = error

    return payload


def normalize_path(raw_path):
    path = urlparse(raw_path).path.rstrip("/")
    return path or "/"


class CoworkingHandler(BaseHTTPRequestHandler):
    server_version = "CoworkingManagerAPI/1.0"

    def do_GET(self):
        try:
            path = normalize_path(self.path)

            if path == "/status":
                self.handle_status()
                return

            if path == "/reservas":
                self.handle_reservas()
                return

            if path.startswith("/reservas/"):
                self.handle_reserva_por_id(path)
                return

            self.send_json(
                HTTPStatus.NOT_FOUND,
                build_response(False, "Rota nao encontrada", None),
            )
        except Exception as exc:
            self.send_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                build_response(
                    False,
                    "Erro interno ao processar a requisicao",
                    None,
                    str(exc),
                ),
            )

    def handle_status(self):
        data = {
            "nome": APP_NAME,
            "versao": APP_VERSION,
            "status": "online",
        }
        self.send_json(
            HTTPStatus.OK,
            build_response(True, "API operacional", data),
        )

    def handle_reservas(self):
        reservas = load_reservas()
        data = {
            "total": len(reservas),
            "items": reservas,
        }
        self.send_json(
            HTTPStatus.OK,
            build_response(True, "Reservas listadas com sucesso", data),
        )

    def handle_reserva_por_id(self, path):
        raw_id = path.split("/")[-1]

        if not raw_id.isdigit():
            self.send_reserva_nao_encontrada()
            return

        reserva_id = int(raw_id)
        reservas = load_reservas()
        reserva = next(
            (item for item in reservas if item.get("id") == reserva_id),
            None,
        )

        if reserva is None:
            self.send_reserva_nao_encontrada()
            return

        self.send_json(
            HTTPStatus.OK,
            build_response(True, "Reserva encontrada", reserva),
        )

    def send_reserva_nao_encontrada(self):
        self.send_json(
            HTTPStatus.NOT_FOUND,
            build_response(False, "Reserva nao encontrada", None),
        )

    def send_json(self, status_code, payload):
        encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(int(status_code))
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format, *args):
        return


def create_server(host="0.0.0.0", port=8000):
    return HTTPServer((host, port), CoworkingHandler)


def run():
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    server = create_server(host, port)
    print(f"{APP_NAME} rodando em http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()

