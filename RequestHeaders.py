# Д.З. При формуванні об'єкту заголовків передбачити, що
# заголовок повинен бути масивом, якщо він повторюється
# Сформувати запит через Postman з кількома однаковими
# заголовками.
#
# Заголовки беремо прямо з HTTP-запиту, а не зі змінних оточення CGI:
# там веб-сервер уже склеює повтори в один рядок "a, b", і його не відрізнити
# від одного заголовка з комою (напр. Accept: text/html, */*).
#
# Запуск: python3 RequestHeaders.py, далі запит на http://localhost:8000/

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "localhost", 8000


# ---------- завдання ----------
def header_name(name):
    # назви заголовків не залежать від регістру: x-color та X-COLOR -> X-Color
    return "-".join(word.capitalize() for word in name.split("-"))


def build_headers(pairs):
    # pairs - усі пари (назва, значення) у порядку надходження, разом з повторами
    headers = {}
    for name, value in pairs:
        name = header_name(name)
        if name not in headers:
            headers[name] = value                   # один раз - просто рядок
        elif isinstance(headers[name], list):
            headers[name].append(value)             # третій і далі - доповнюємо масив
        else:
            headers[name] = [headers[name], value]  # повтор - створюємо масив
    return headers


# ---------- сервер ----------
class HeadersHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_error(404)
            return
        headers = build_headers(self.headers.items())
        body = json.dumps(headers, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_server():
    with ThreadingHTTPServer((HOST, PORT), HeadersHandler) as server:
        print(f"Сервер запущено: http://{HOST}:{PORT}/ (Ctrl+C - зупинити)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер зупинено")


if __name__ == "__main__":
    run_server()
