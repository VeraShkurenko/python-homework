# Д.З. Вилучити з CgiRequest дані про рядок запиту, оскільки
# в ньому передається токен перевірки диспетчера доступу.
# *Замінити поле 'env' на 'headers' (за рез-тами попередніх ДЗ)
#
# Веб-сервер спрямовує всі запити на цей файл (диспетчер доступу) і додає
# до рядка запиту службові параметри: /user?x=10 -> ?_token=...&_path=/user&x=10
# Диспетчер перевіряє токен і створює CgiRequest вже без нього.
#
# Запуск вручну (python3 CgiRequest.py) стартує локальний сервер для перевірки.

import hmac
import os
import secrets
import subprocess
import sys
from http.server import ThreadingHTTPServer
from urllib.parse import unquote, urlencode

from CgiHeaders import HOST, PORT, CgiHandler, request_headers
from CgiQueryParams import format_value, parse_query

TOKEN_PARAM = "_token"
PATH_PARAM = "_path"


# ---------- завдання ----------
class CgiRequest:
    # Полів env та query_string немає: в обох був би рядок запиту з токеном.
    # Замість env - лише заголовки, query_params - без службових параметрів.
    def __init__(self, method, path, query_params, headers):
        self.method = method
        self.path = path
        self.query_params = query_params
        self.headers = headers


# ---------- диспетчер доступу ----------
class AccessError(Exception):
    pass


def create_request(environ):
    params = parse_query(environ.get("QUERY_STRING", ""))
    token = params.pop(TOKEN_PARAM, "")
    path = params.pop(PATH_PARAM, "/")
    expected = environ.get("ACCESS_TOKEN", "")
    # list - параметр продубльовано, тобто його намагались підмінити в адресі
    if not expected or isinstance(token, list) or isinstance(path, list):
        raise AccessError
    if not hmac.compare_digest(token.encode(), expected.encode()):
        raise AccessError
    return CgiRequest(environ.get("REQUEST_METHOD", "GET"), path,
                      params, request_headers(environ))


def describe(request):
    lines = ["Поля CgiRequest:"]
    for field, value in vars(request).items():
        if isinstance(value, dict):
            lines.append(f"\n{field}:")
            lines += [f"  {k}: {format_value(v)}" for k, v in value.items()]
        else:
            lines.append(f"\n{field}: {value}")
    return "\n".join(lines)


def cgi_response(environ):
    try:
        status, body = "200 OK", describe(create_request(environ))
    except AccessError:
        status, body = "403 Forbidden", "403: доступ лише через диспетчер"
    return (f"Status: {status}\r\n"
            "Content-Type: text/plain; charset=utf-8\r\n"
            "\r\n" + body + "\n")


# ---------- локальний сервер для перевірки ----------
class DispatcherHandler(CgiHandler):
    token = secrets.token_hex(16)  # новий при кожному запуску, у коді не зберігається

    def cgi_environ(self):
        env = super().cgi_environ()
        service = urlencode({TOKEN_PARAM: self.token,
                             PATH_PARAM: unquote(env["SCRIPT_NAME"])})
        env["QUERY_STRING"] = service + "&" + env["QUERY_STRING"]
        env["ACCESS_TOKEN"] = self.token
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
        headers = dict(line.split(": ", 1) for line in head.decode("ascii").split("\r\n"))
        self.send_response(int(headers.pop("Status").split()[0]))
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_server():
    with ThreadingHTTPServer((HOST, PORT), DispatcherHandler) as server:
        print(f"Сервер запущено: http://{HOST}:{PORT}/user?x=10&x=20&y=30 "
              "(Ctrl+C - зупинити)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер зупинено")


if __name__ == "__main__":
    if "GATEWAY_INTERFACE" in os.environ:  # цю змінну задає веб-сервер
        sys.stdout.buffer.write(cgi_response(os.environ).encode("utf-8", "replace"))
    else:
        run_server()
