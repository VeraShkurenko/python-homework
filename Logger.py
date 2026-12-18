# Д.З. Розширити логер: доповнити дані, що зберігаються інформацією про
# - момент (мітка часу та класична дата)
# - назва методу, що спричинила помилку
# - запит з деталями
#
# Запуск: python3 Logger.py, далі запити, що спричиняють помилки:
# GET  http://localhost:8000/user?age=abc
# POST http://localhost:8000/user з тілом, яке не є JSON
# Журнал зберігається у файлі errors.json поруч із програмою.

import json
import os
import threading
import time
import traceback
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from CgiQueryParams import parse_query
from RequestHeaders import build_headers

HOST, PORT = "localhost", 8000
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(PROJECT_DIR, "errors.json")
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
SECRETS = ("Authorization", "Cookie", "_token")  # ці значення в журнал не пишемо
MAX_BODY = 1000  # довше тіло запиту в журналі обрізаємо


class Request:
    def __init__(self, method, path, query_params, headers, body=b""):
        self.method = method
        self.path = path
        self.query_params = query_params
        self.headers = headers
        self.body = body


# ---------- завдання ----------
def error_method(error):
    # Помилка може виникнути глибоко в бібліотеці (напр. у json), тому беремо
    # останній виклик саме з файлів проєкту
    frames = [frame for frame, _ in traceback.walk_tb(error.__traceback__)]
    own = [f for f in frames
           if os.path.dirname(os.path.abspath(f.f_code.co_filename)) == PROJECT_DIR]
    if not frames:
        return None  # помилку створено, але не викинуто через raise
    code = (own or frames)[-1].f_code
    # co_qualname (Python 3.11+) містить і клас: UserController.do_get
    return getattr(code, "co_qualname", code.co_name)


def hide_secrets(values):
    return {name: "***" if name in SECRETS else value for name, value in values.items()}


def request_details(request):
    return {
        "method": request.method,
        "path": request.path,
        "query_params": hide_secrets(request.query_params),
        "headers": hide_secrets(request.headers),
        "body": request.body[:MAX_BODY].decode("utf-8", "backslashreplace"),
    }


class Logger:
    def __init__(self, path=LOG_FILE):
        self.path = path
        self.lock = threading.Lock()  # сервер обробляє запити в різних потоках

    def error(self, error, request):
        moment = time.time()
        record = {
            "timestamp": moment,
            "date": datetime.fromtimestamp(moment).strftime(DATE_FORMAT),
            "error": type(error).__name__,
            "message": str(error),
            "method": error_method(error),
            "request": request_details(request),
        }
        with self.lock:
            records = self.read()
            records.append(record)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(records, f, ensure_ascii=False, indent=2)
        return record

    def read(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return []
        except ValueError:
            # пошкоджений журнал не затираємо, а відкладаємо вбік
            os.replace(self.path, self.path + ".bad")
            return []


# ---------- контролер, у якому виникають помилки ----------
class UserController:
    def __init__(self, request):
        self.request = request

    def do_get(self):
        return f"Вік: {int(self.request.query_params['age'])}"

    def do_post(self):
        return f"Отримано: {json.loads(self.request.body)}"


# ---------- сервер ----------
class LoggingHandler(BaseHTTPRequestHandler):
    logger = Logger()

    def create_request(self):
        path, _, query = self.path.partition("?")
        length = self.headers.get("Content-Length", "")
        body = self.rfile.read(int(length)) if length.isascii() and length.isdigit() else b""
        return Request(self.command, path, parse_query(query),
                       build_headers(self.headers.items()), body)

    def handle_request(self):
        if self.path == "/favicon.ico":
            self.send_error(404)
            return
        request = self.create_request()
        controller = UserController(request)
        try:
            action = controller.do_post if request.method == "POST" else controller.do_get
            status, text = 200, action()
        except Exception as error:
            record = self.logger.error(error, request)
            # деталі лише в журналі, користувачу - загальна відповідь
            status, text = 500, "500: помилка сервера, її записано в журнал"
            print(f"{record['date']} {record['method']}: "
                  f"{record['error']}: {record['message']}", flush=True)
        self.send_text(status, text)

    do_GET = do_POST = handle_request

    def send_text(self, status, text):
        data = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def run_server():
    with ThreadingHTTPServer((HOST, PORT), LoggingHandler) as server:
        print(f"Сервер запущено: http://{HOST}:{PORT}/user?age=20 (Ctrl+C - зупинити)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер зупинено")


if __name__ == "__main__":
    run_server()
