# Д.З. Додати до UserController do_post можливість прийому даних
# за форматом multipart/form-data. Розбір даних не є обов'язковим,
# головна задача - вивести тіло пакету.
# Прикласти скріншоти відповіді у Postman.
#
# Запуск: python3 UserController.py, далі у Postman:
# POST http://localhost:8000/user, Body -> form-data

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "localhost", 8000
MULTIPART = "multipart/form-data"


# ---------- завдання ----------
class UserController:
    # Кожен метод повертає пару: статус відповіді та її текст
    def __init__(self, content_type="", body=b""):
        self.content_type = content_type
        self.body = body  # саме байти: у формі можуть бути й файли

    def do_get(self):
        return 200, f"Надішліть POST-запит у форматі {MULTIPART}"

    def do_post(self):
        # Content-Type: multipart/form-data; boundary=... - потрібна частина до ";"
        media_type = self.content_type.partition(";")[0].strip().lower()
        if media_type != MULTIPART:
            return 415, f"Очікується {MULTIPART}, отримано: {media_type or 'не зазначено'}"
        # байти, що не є текстом (напр. зображення), виводимо як \xNN
        body = self.body.decode("utf-8", "backslashreplace")
        return 200, (f"Content-Type: {self.content_type}\n"
                     f"Розмір тіла: {len(self.body)} байт\n"
                     "\n"
                     f"{body}")


# ---------- сервер ----------
class UserHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_text(*UserController().do_get())

    def do_POST(self):
        # Content-Length показує, скільки байтів тіла треба прочитати
        length = self.headers.get("Content-Length", "")
        if not (length.isascii() and length.isdigit()):
            self.send_text(411, "Потрібен заголовок Content-Length")
            return
        body = self.rfile.read(int(length))
        controller = UserController(self.headers.get("Content-Type", ""), body)
        self.send_text(*controller.do_post())

    def send_text(self, status, text):
        data = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def run_server():
    with ThreadingHTTPServer((HOST, PORT), UserHandler) as server:
        print(f"Сервер запущено: http://{HOST}:{PORT}/user (Ctrl+C - зупинити)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер зупинено")


if __name__ == "__main__":
    run_server()
