# Д.З. CGI: Вилучити з змінних оточення дані про заголовки запиту:
# вони всі починаються з префіксу HTTP_, далі слідує заголовок
# в стилі UPPER_CASE та його значення.
# Реалізувати відображення лише заголовків у традиційному стилі
# Cache-Control: max-age=0
#
# Файл працює у двох режимах:
#   - його запускає веб-сервер (Apache тощо) - це звичайний CGI-скрипт;
#   - запуск вручну (python3 CgiHeaders.py) - стартує локальний сервер,
#     який на кожен запит викликає цей самий файл за правилами CGI.

import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PREFIX = "HTTP_"
HOST, PORT = "localhost", 8000


# ---------- завдання ----------
def header_name(variable):
    # HTTP_CACHE_CONTROL -> Cache-Control
    words = variable[len(PREFIX):].split("_")
    return "-".join(word.capitalize() for word in words)


def request_headers(environ):
    # лише змінні з префіксом HTTP_, решта оточення ігнорується
    return {header_name(key): value
            for key, value in sorted(environ.items())
            if key.startswith(PREFIX)}


def cgi_response(environ):
    lines = [f"{name}: {value}" for name, value in request_headers(environ).items()]
    # заголовки відповіді, порожній рядок, тіло
    return ("Content-Type: text/plain; charset=utf-8\r\n"
            "\r\n" + "\n".join(lines) + "\n")


# ---------- локальний сервер для перевірки ----------
class CgiHandler(BaseHTTPRequestHandler):
    def cgi_environ(self):
        # прибираємо чужі HTTP_* (напр. HTTP_PROXY) - потрібні лише заголовки запиту
        env = {k: v for k, v in os.environ.items() if not k.startswith(PREFIX)}
        path, _, query = self.path.partition("?")
        env.update(GATEWAY_INTERFACE="CGI/1.1", REQUEST_METHOD=self.command,
                   SCRIPT_NAME=path, QUERY_STRING=query,
                   SERVER_PROTOCOL=self.request_version,
                   REMOTE_ADDR=self.client_address[0])
        for name in set(key.lower() for key in self.headers):
            # ці два заголовки CGI передає без префіксу HTTP_
            if name in ("content-type", "content-length"):
                continue
            separator = "; " if name == "cookie" else ", "
            variable = PREFIX + name.upper().replace("-", "_")
            env[variable] = separator.join(self.headers.get_all(name))
        return env

    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_error(404)
            return
        result = subprocess.run([sys.executable, os.path.abspath(__file__)],
                                env=self.cgi_environ(), stdout=subprocess.PIPE)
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
        print(f"Сервер запущено: http://{HOST}:{PORT}/ (Ctrl+C - зупинити)", flush=True)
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
