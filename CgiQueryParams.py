# Д.З. CGI: Удосконалити роботу з query params: передбачити
# можливість формування масиву (list) за умови дублювання
# ключа параметру: ?x=10&x=20&y=30 -> x:[10,20], y:30
#
# Файл працює у двох режимах:
#   - його запускає веб-сервер (Apache тощо) - це звичайний CGI-скрипт;
#   - запуск вручну (python3 CgiQueryParams.py) - стартує локальний сервер,
#     який на кожен запит викликає цей самий файл за правилами CGI.

import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote_plus

HOST, PORT = "localhost", 8000


# ---------- завдання ----------
def parse_query(query_string):
    params = {}
    for pair in query_string.split("&"):
        if not pair:
            continue  # порожній запит або зайвий "&"
        key, _, value = pair.partition("=")
        # %D0%9A -> К, "+" -> пробіл; лише після поділу на "&" та "="
        key, value = unquote_plus(key), unquote_plus(value)
        if key not in params:
            params[key] = value             # перша поява - просто значення
        elif isinstance(params[key], list):
            params[key].append(value)       # третя і далі - доповнюємо масив
        else:
            params[key] = [params[key], value]  # друга поява - створюємо масив
    return params


def format_value(value):
    if isinstance(value, list):
        return "[" + ", ".join(value) + "]"
    return value


def cgi_response(environ):
    query_string = environ.get("QUERY_STRING", "")
    lines = [f"Запит: ?{query_string}", ""]
    params = parse_query(query_string)
    lines += [f"{key}: {format_value(value)}" for key, value in params.items()]
    if not params:
        lines.append("Параметрів немає")
    # заголовки відповіді, порожній рядок, тіло
    return ("Content-Type: text/plain; charset=utf-8\r\n"
            "\r\n" + "\n".join(lines) + "\n")


# ---------- локальний сервер для перевірки ----------
class CgiHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/favicon.ico":
            self.send_error(404)
            return
        env = dict(os.environ, GATEWAY_INTERFACE="CGI/1.1",
                   REQUEST_METHOD=self.command, SCRIPT_NAME=path,
                   QUERY_STRING=query, SERVER_PROTOCOL=self.request_version,
                   REMOTE_ADDR=self.client_address[0])
        result = subprocess.run([sys.executable, os.path.abspath(__file__)],
                                env=env, stdout=subprocess.PIPE)
        if result.returncode != 0:
            self.send_error(500)
            return
        head, _, body = result.stdout.partition(b"\r\n\r\n")
        self.send_response(200)
        for line in head.decode("ascii").split("\r\n"):
            name, _, value = line.partition(":")
            self.send_header(name, value.strip())
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_server():
    with ThreadingHTTPServer((HOST, PORT), CgiHandler) as server:
        print(f"Сервер запущено: http://{HOST}:{PORT}/?x=10&x=20&y=30 "
              "(Ctrl+C - зупинити)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер зупинено")


if __name__ == "__main__":
    if "GATEWAY_INTERFACE" in os.environ:  # цю змінну задає веб-сервер
        # пишемо байти, щоб Windows не замінила \r\n на \r\r\n
        sys.stdout.buffer.write(cgi_response(os.environ).encode("utf-8", "replace"))
    else:
        run_server()
